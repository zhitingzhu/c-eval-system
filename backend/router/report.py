"""
评估报告路由
"""
import json
from collections import Counter
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from database import get_conn
from ai_evaluator import evaluate_code, generate_teaching_suggestion
from io import BytesIO
import os

router = APIRouter(prefix="/api/report", tags=["报告"])

REPORT_DIR = os.path.join(os.path.dirname(__file__), "..", "reports")
os.makedirs(REPORT_DIR, exist_ok=True)


def generate_report(lesson_id: int) -> dict:
    """生成/更新课时评估报告"""
    conn = get_conn()
    cur = conn.cursor()

    # 获取课时信息
    cur.execute("SELECT * FROM lesson WHERE id = ?", (lesson_id,))
    lesson = cur.fetchone()
    if not lesson:
        conn.close()
        return {"code": 404, "msg": "课时不存在"}

    points = json.loads(lesson["points"]) if isinstance(lesson["points"], str) else lesson["points"]
    total_students = lesson["total_students"] or 30

    # 获取所有提交
    cur.execute("SELECT * FROM submit WHERE lesson_id = ?", (lesson_id,))
    submits = cur.fetchall()
    conn.close()

    submit_num = len(submits)

    # 统计
    error_stats = Counter()
    point_master = {p: 0 for p in points}
    scores = []
    correct_count = 0

    for s in submits:
        ai_result = json.loads(s["ai_result"]) if s["ai_result"] else {}
        score = ai_result.get("score", 0)
        scores.append(score)
        if score >= 60:
            correct_count += 1

        # 统计错误类型（支持多个）
        error_types = ai_result.get("error_types", [])
        if error_types:
            for et in error_types:
                error_stats[et] += 1
        else:
            # 兼容旧数据
            err_type = ai_result.get("error_type", "其他错误")
            error_stats[err_type] += 1

        # 统计知识点掌握
        for mp in ai_result.get("mastered_points", []):
            if mp in point_master:
                point_master[mp] += 1

    # 掌握率
    master_rate = f"{int(correct_count / submit_num * 100)}%" if submit_num > 0 else "0%"

    # 知识点掌握
    point_stats = {
        p: f"{int(point_master[p] / submit_num * 100)}%" if submit_num > 0 else "0%"
        for p in points
    }

    # 得分分布
    score_distribution = {
        "优秀": sum(1 for x in scores if x >= 90),
        "良好": sum(1 for x in scores if 80 <= x < 90),
        "合格": sum(1 for x in scores if 60 <= x < 80),
        "待提升": sum(1 for x in scores if x < 60),
    }

    # 错误统计 TOP5 + 其他
    all_errors = error_stats.most_common()
    top5_errors = dict(all_errors[:5])
    other_count = sum(count for _, count in all_errors[5:])
    if other_count > 0:
        top5_errors["其他"] = other_count

    avg_score = int(sum(scores) / len(scores)) if scores else 0

    # 调用 AI 生成教学建议
    ai_suggest_data = {}
    ai_suggest_text = ""
    try:
        ai_suggest_data = generate_teaching_suggestion(
            lesson_title=lesson["title"],
            points=points,
            task=lesson["task"],
            submit_count=submit_num,
            avg_score=avg_score,
            score_distribution=score_distribution,
            point_stats=point_stats,
            error_stats=top5_errors
        )
        # 合并所有建议为文本
        suggest_parts = []
        if ai_suggest_data.get("evaluation"):
            suggest_parts.append(ai_suggest_data["evaluation"])
        if ai_suggest_data.get("suggestions"):
            suggest_parts.extend(ai_suggest_data["suggestions"])
        if ai_suggest_data.get("分层建议"):
            分层 = ai_suggest_data["分层建议"]
            if isinstance(分层, dict):
                for level, advice in 分层.items():
                    if advice:
                        suggest_parts.append(f"【{level}】{advice}")
        ai_suggest_text = "\n".join(suggest_parts)
    except Exception as e:
        ai_suggest_text = f"教学建议生成失败：{str(e)}"

    # 保存报告
    report_data = {
        "total_num": total_students,
        "submit_num": submit_num,
        "master_rate": master_rate,
        "error_stats": top5_errors,
        "point_stats": point_stats,
        "score_distribution": score_distribution,
        "ai_suggest": ai_suggest_data,
        "ai_suggest_text": ai_suggest_text,
        "lesson_title": lesson["title"],
        "avg_score": avg_score
    }

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO report (lesson_id, total_num, submit_num, master_rate, error_stats, ai_suggest)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (lesson_id, total_students, submit_num, master_rate,
          json.dumps(report_data, ensure_ascii=False), json.dumps(ai_suggest_data, ensure_ascii=False)))
    # 更新课时状态
    cur.execute("UPDATE lesson SET status=2 WHERE id=?", (lesson_id,))
    conn.commit()
    conn.close()

    return {"code": 200, "data": report_data}


@router.post("/evaluate")
def trigger_evaluate(token: str = "", lesson_id: int = 0):
    """手动触发AI批量评估"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM lesson WHERE id = ?", (lesson_id,))
    lesson = cur.fetchone()
    conn.close()

    if not lesson:
        return {"code": 404, "msg": "课时不存在"}

    # 更新状态为评估中
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE lesson SET status=1 WHERE id=?", (lesson_id,))
    conn.commit()
    conn.close()

    # 生成报告
    result = generate_report(lesson_id)
    return result


@router.get("/dashboard")
def get_dashboard(token: str = "", lesson_id: int = 0):
    """获取 Dashboard 数据"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM report WHERE lesson_id = ?", (lesson_id,))
    report = cur.fetchone()
    cur.execute("SELECT * FROM lesson WHERE id = ?", (lesson_id,))
    lesson = cur.fetchone()
    conn.close()

    if not lesson:
        return {"code": 404, "msg": "课时不存在"}

    if not report:
        # 还没生成报告，先统计现有数据
        conn2 = get_conn()
        cur2 = conn2.cursor()
        cur2.execute("SELECT COUNT(*) as cnt FROM submit WHERE lesson_id=?", (lesson_id,))
        submit_num = cur2.fetchone()["cnt"]
        cur2.execute("SELECT COUNT(*) as cnt FROM submit WHERE lesson_id=? AND score>=60", (lesson_id,))
        correct = cur2.fetchone()["cnt"]
        master_rate = f"{int(correct/submit_num*100)}%" if submit_num > 0 else "0%"
        conn2.close()

        return {
            "code": 200,
            "data": {
                "total_num": lesson["total_students"] or 0,
                "submit_num": submit_num,
                "master_rate": master_rate,
                "point_stats": {},
                "error_stats": {},
                "score_distribution": {"优秀": 0, "良好": 0, "合格": 0, "待提升": 0},
                "ai_suggest": {"evaluation": "请先触发AI评估"}
            }
        }

    report_data = json.loads(report["error_stats"]) if isinstance(report["error_stats"], str) else {}
    report_dict = dict(report) if report else {}
    
    # 解析 ai_suggest 字段（sqlite3.Row 需要用索引访问）
    ai_suggest_data = {}
    ai_suggest_str = ""
    try:
        ai_suggest_str = report["ai_suggest"] or ""
    except:
        pass
    if ai_suggest_str:
        try:
            ai_suggest_data = json.loads(ai_suggest_str)
        except:
            ai_suggest_data = {"evaluation": ai_suggest_str}
    
    return {
        "code": 200,
        "data": {
            "total_num": report_dict.get("total_num", 0),
            "submit_num": report_dict.get("submit_num", 0),
            "master_rate": report_dict.get("master_rate", "0%"),
            "error_stats": report_data.get("error_stats", {}),
            "point_stats": report_data.get("point_stats", {}),
            "score_distribution": report_data.get("score_distribution", {}),
            "ai_suggest": ai_suggest_data,
            "avg_score": report_data.get("avg_score", 0)
        }
    }


@router.get("/detail")
def get_detail(token: str = "", lesson_id: int = 0):
    """获取详细报告"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM report WHERE lesson_id = ?", (lesson_id,))
    report = cur.fetchone()
    cur.execute("SELECT * FROM lesson WHERE id = ?", (lesson_id,))
    lesson = cur.fetchone()
    cur.execute("""
        SELECT student_id, code, score, ai_result, created_at
        FROM submit WHERE lesson_id=? ORDER BY score DESC
    """, (lesson_id,))
    submits = cur.fetchall()
    conn.close()

    if not lesson:
        return {"code": 404, "msg": "课时不存在"}

    report_data = {}
    ai_suggest_data = {}
    if report:
        # 从 error_stats 读取完整的报告数据（包含 point_stats, score_distribution 等）
        report_data = json.loads(report["error_stats"]) if isinstance(report["error_stats"], str) else {}
        # 如果没有完整数据，从基础字段构建
        if not report_data.get("point_stats"):
            report_data = {
                "error_stats": json.loads(report["error_stats"]) if isinstance(report["error_stats"], str) else {},
                "total_num": report["total_num"],
                "submit_num": report["submit_num"],
                "master_rate": report["master_rate"]
            }
        # 直接从数据库读取 ai_suggest 字段（sqlite3.Row 需要用索引访问）
        ai_suggest_str = ""
        try:
            ai_suggest_str = report["ai_suggest"] or ""
        except:
            pass
        if ai_suggest_str:
            try:
                ai_suggest_data = json.loads(ai_suggest_str)
            except:
                ai_suggest_data = {"evaluation": ai_suggest_str}

    # 匿名化学生代码展示（优先展示有错误的学生）
    typical_errors = []
    # 先找出有错误的学生
    students_with_errors = [s for s in submits if s["score"] < 85]
    # 如果有足够的有错误的学生，展示他们；否则展示所有学生
    display_submits = students_with_errors[:5] if len(students_with_errors) >= 3 else submits[:5]
    
    for idx, s in enumerate(display_submits):
        ai = json.loads(s["ai_result"]) if s["ai_result"] else {}
        # 兼容旧数据格式：error_types 是数组，error_type 是单个字符串
        error_types = ai.get("error_types", [])
        if not error_types and ai.get("error_type"):
            # 旧格式：将 error_type 转换为 error_types 数组
            error_types = [ai.get("error_type")]
        typical_errors.append({
            "student_id": f"学生{ idx + 1 }",
            "code": s["code"][:200] + ("..." if len(s["code"]) > 200 else ""),
            "score": s["score"],
            "error_types": error_types,
            "error_type": ", ".join(error_types) if error_types else "无明显错误",
            "analysis": ai.get("analysis", ""),
            "suggestion": ai.get("suggestion", "")
        })

    return {
        "code": 200,
        "data": {
            "lesson": {
                "id": lesson["id"],
                "title": lesson["title"],
                "points": json.loads(lesson["points"]) if isinstance(lesson["points"], str) else lesson["points"],
                "task": lesson["task"]
            },
            "report": report_data,
            "ai_suggest": ai_suggest_data,
            "typical_errors": typical_errors,
            "total_submit": len(submits)
        }
    }


@router.get("/export")
def export_pdf(token: str = "", lesson_id: int = 0):
    """导出PDF报告"""
    from router.user import verify_token
    user = verify_token(token)
    if not user:
        return {"code": 401, "msg": "未登录"}

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
    except ImportError:
        return {"code": 500, "msg": "PDF库未安装，请运行: pip install reportlab"}

    # 注册中文字体
    try:
        pdfmetrics.registerFont(TTFont('SimHei', 'C:/Windows/Fonts/simhei.ttf'))
        pdfmetrics.registerFont(TTFont('SimSun', 'C:/Windows/Fonts/simsun.ttc'))
        font_name = 'SimHei'
    except:
        font_name = 'Helvetica'

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM lesson WHERE id = ?", (lesson_id,))
    lesson = cur.fetchone()
    cur.execute("SELECT * FROM report WHERE lesson_id = ?", (lesson_id,))
    report = cur.fetchone()
    conn.close()

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontName=font_name, fontSize=18, spaceAfter=12)
    heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], fontName=font_name, fontSize=13, spaceAfter=8, spaceBefore=16)
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontName=font_name, fontSize=10, leading=18)

    story = []
    story.append(Paragraph(f"《{lesson['title']}》教学效果评估报告", title_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    story.append(Spacer(1, 0.3*cm))

    if report:
        rd = json.loads(report["error_stats"]) if isinstance(report["error_stats"], str) else {}
        stats_data = [
            ["指标", "数值"],
            ["班级总人数", str(rd.get("total_num", report["total_num"]))],
            ["提交人数", str(rd.get("submit_num", report["submit_num"]))],
            ["班级掌握率", rd.get("master_rate", report["master_rate"])],
            ["平均分", str(rd.get("avg_score", 0))],
        ]
        t = Table(stats_data, colWidths=[6*cm, 4*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,-1), font_name),
            ('FONTSIZE', (0,0), (-1,-1), 10),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F2F2F2')]),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.3*cm))

        # AI教学建议
        ai_suggest_data = {}
        ai_suggest_str = ""
        try:
            ai_suggest_str = report["ai_suggest"] or ""
        except:
            pass
        if ai_suggest_str:
            try:
                ai_suggest_data = json.loads(ai_suggest_str)
            except:
                ai_suggest_data = {"evaluation": ai_suggest_str}
        
        if ai_suggest_data:
            story.append(Paragraph("AI教学建议", heading_style))
            if ai_suggest_data.get("evaluation"):
                story.append(Paragraph(ai_suggest_data["evaluation"], body_style))
                story.append(Spacer(1, 0.2*cm))
            if ai_suggest_data.get("weak_points"):
                weak_points_text = "薄弱知识点：" + "、".join(ai_suggest_data["weak_points"])
                story.append(Paragraph(weak_points_text, body_style))
                story.append(Spacer(1, 0.2*cm))
            if ai_suggest_data.get("top_errors"):
                story.append(Paragraph("高频错误分析：", body_style))
                for error in ai_suggest_data["top_errors"]:
                    error_text = f"• {error.get('error_type', '')}（占比{error.get('percentage', 0)}%）：{error.get('cause', '')}"
                    story.append(Paragraph(error_text, body_style))
                story.append(Spacer(1, 0.2*cm))
            if ai_suggest_data.get("suggestions"):
                story.append(Paragraph("教学建议：", body_style))
                for s in ai_suggest_data["suggestions"]:
                    story.append(Paragraph(f"• {s}", body_style))
                story.append(Spacer(1, 0.2*cm))
            if ai_suggest_data.get("分层建议"):
                story.append(Paragraph("分层建议：", body_style))
                for level, advice in ai_suggest_data["分层建议"].items():
                    story.append(Paragraph(f"• {level}：{advice}", body_style))
    else:
        story.append(Paragraph("暂无评估数据", body_style))

    doc.build(story)
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{lesson_id}.pdf"}
    )
