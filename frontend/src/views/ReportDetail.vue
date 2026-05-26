<template>
  <div class="detail-page">
    <!-- 顶部栏 -->
    <div class="topbar">
      <div class="topbar-left">
        <el-button text @click="goBack">← 返回</el-button>
        <span class="page-title">📝 详细评估报告</span>
      </div>
      <el-button type="primary" plain @click="handleExport">📄 导出PDF</el-button>
    </div>

    <div class="container">
      <div v-if="loading" class="loading">
        <el-icon class="is-loading" :size="40"><Loading /></el-icon>
        <p>加载报告数据...</p>
      </div>

      <div v-else-if="detail">
        <!-- 报告头 -->
        <div class="report-header">
          <h2>《{{ detail.lesson?.title }}》评估报告</h2>
          <div class="header-stats">
            <span>📋 提交人数：<strong>{{ detail.total_submit }}</strong></span>
            <span>📅 评估时间：<strong>{{ new Date().toLocaleDateString('zh-CN') }}</strong></span>
          </div>
        </div>

        <!-- 知识点详情 -->
        <div class="section-card">
          <div class="section-title">🎯 知识点掌握详情</div>
          <div class="points-table">
            <div v-for="(rate, point) in (detail.report?.point_stats || {})" :key="point" class="point-row">
              <span class="point-name">{{ point }}</span>
              <div class="point-bar-wrap">
                <div class="point-bar" :style="{ width: rate }" :class="rateClass(rate)"></div>
              </div>
              <span class="point-rate" :class="rateClass(rate)">{{ rate }}</span>
            </div>
          </div>
        </div>

        <!-- 错误类型统计 TOP5 + 其他 -->
        <div class="section-card">
          <div class="section-title">⚠️ 错误类型统计</div>
          <div v-if="sortedErrorStats.length" class="error-list">
            <div v-for="(item, idx) in sortedErrorStats" :key="item.type" class="error-item">
              <span class="error-rank" v-if="idx < 5">{{ idx + 1 }}</span>
              <span class="error-rank other" v-else>其他</span>
              <span class="error-type">{{ item.type }}</span>
              <div class="error-bar-wrap">
                <div class="error-bar" :style="{ width: errorWidth(item.count) }"></div>
              </div>
              <span class="error-count">{{ item.count }}人</span>
            </div>
            <p v-if="otherErrors.length" class="other-tip">
              其他错误：{{ otherErrors.map(e => `${e.type}(${e.count}人)`).join('、') }}
            </p>
          </div>
          <p v-else class="empty-tip">暂无错误数据</p>
        </div>

        <!-- 典型错误代码 -->
        <div class="section-card">
          <div class="section-title">💻 典型错误代码（匿名展示）</div>
          <div v-if="detail.typical_errors?.length" class="code-list">
            <div v-for="err in detail.typical_errors" :key="err.student_id" class="code-item">
              <div class="code-header">
                <span class="code-student">{{ err.student_id }}</span>
                <span class="code-score" :class="scoreClass(err.score)">{{ err.score }}分</span>
                <div class="code-errors">
                  <span v-for="et in (err.error_types || [err.error_type])" :key="et" class="code-etype">{{ et }}</span>
                </div>
              </div>
              <pre class="code-pre">{{ err.code }}</pre>
              <div class="code-analysis">
                <span>📝 {{ err.analysis }}</span>
                <span v-if="err.suggestion"> → {{ err.suggestion }}</span>
              </div>
            </div>
          </div>
          <p v-else class="empty-tip">暂无代码数据，请先收集学生提交</p>
        </div>

        <!-- AI教学建议 -->
        <div class="section-card suggest">
          <div class="section-title">💡 AI教学建议</div>
          <div class="suggest-content" v-if="formattedSuggestion">
            <div class="suggest-section">
              <div class="suggest-subtitle">📊 整体评估</div>
              <p>{{ formattedSuggestion.evaluation }}</p>
            </div>
            <div class="suggest-section">
              <div class="suggest-subtitle">🎯 薄弱知识点</div>
              <div class="suggest-tags">
                <span v-for="(point, idx) in formattedSuggestion.weak_points" :key="idx" class="suggest-tag">{{ point }}</span>
              </div>
            </div>
            <div class="suggest-section">
              <div class="suggest-subtitle">⚠️ 高频错误</div>
              <div v-for="(error, idx) in formattedSuggestion.top_errors" :key="idx" class="suggest-error">
                <span class="error-name">{{ error.error_type }}</span>
                <span class="error-info">（{{ error.percentage }}%）{{ error.cause }}</span>
              </div>
            </div>
            <div class="suggest-section">
              <div class="suggest-subtitle">💡 教学建议</div>
              <ul>
                <li v-for="(suggestion, idx) in formattedSuggestion.suggestions" :key="idx">{{ idx + 1 }}. {{ suggestion }}</li>
              </ul>
            </div>
            <div class="suggest-section">
              <div class="suggest-subtitle">🎓 分层建议</div>
              <div class="tiered-box">
                <div class="tier-row">
                  <span class="tier-badge excellent">优秀学生</span>
                  <span>{{ formattedSuggestion.分层建议?.优秀学生 }}</span>
                </div>
                <div class="tier-row">
                  <span class="tier-badge medium">中等学生</span>
                  <span>{{ formattedSuggestion.分层建议?.中等学生 }}</span>
                </div>
                <div class="tier-row">
                  <span class="tier-badge weak">薄弱学生</span>
                  <span>{{ formattedSuggestion.分层建议?.薄弱学生 }}</span>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="suggest-content">
            <div v-if="detail.ai_suggest">{{ detail.ai_suggest }}</div>
            <div v-else>暂无建议</div>
          </div>
        </div>

        <!-- 操作 -->
        <div class="action-row">
          <el-button size="large" @click="goBack">← 返回列表</el-button>
          <el-button type="primary" size="large" @click="handleExport">📄 导出PDF报告</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getDetail, exportPdf } from '../api'

const router = useRouter()
const route = useRoute()
const lessonId = ref(Number(route.query.id || 0))
const loading = ref(true)
const detail = ref(null)
const maxError = ref(1)
const token = () => localStorage.getItem('token')

// 计算排序后的错误统计（TOP5 + 其他）
const sortedErrorStats = computed(() => {
  const stats = detail.value?.report?.error_stats || {}
  const items = Object.entries(stats)
    .map(([type, count]) => ({ type, count }))
    .sort((a, b) => b.count - a.count)
  return items
})

const otherErrors = computed(() => {
  if (sortedErrorStats.value.length <= 5) return []
  return sortedErrorStats.value.slice(5)
})

const hasAiSuggest = computed(() => {
  const s = detail.value?.ai_suggest
  if (!s) return false
  if (typeof s === 'string' && s.trim()) return true
  if (typeof s === 'object' && Object.keys(s).length > 0) return true
  return false
})

const parsedSuggest = computed(() => {
  const text = detail.value?.ai_suggest
  if (!text || typeof text !== 'string') return false
  return text.includes('【') || text.includes('##')
})

const formattedSuggestion = computed(() => {
  const aiSuggest = detail.value?.ai_suggest
  if (!aiSuggest) {
    console.log('aiSuggest is null or undefined')
    return null
  }
  try {
    let parsed
    if (typeof aiSuggest === 'string') {
      parsed = JSON.parse(aiSuggest)
    } else {
      parsed = aiSuggest
    }
    console.log('formattedSuggestion:', parsed)
    return parsed
  } catch (e) {
    console.error('JSON parse error:', e)
    return null
  }
})

const formattedSuggest = computed(() => {
  const text = detail.value?.ai_suggest
  if (!text) return ''
  
  // 如果是对象，转换为字符串显示
  const str = typeof text === 'string' ? text : JSON.stringify(text, null, 2)
  
  // 处理 markdown 格式或特殊标记
  return str
    .replace(/\n/g, '<br>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/【(.*?)】/g, '<div class="suggest-heading">$1</div>')
    .replace(/## /g, '<div class="suggest-heading">')
    .replace(/(## )/g, '</div>$1')
})

const rateClass = (rate) => {
  const n = parseInt(rate)
  if (n >= 80) return 'good'
  if (n >= 50) return 'mid'
  return 'bad'
}

const scoreClass = (s) => {
  if (s >= 90) return 'score-excellent'
  if (s >= 60) return 'score-ok'
  return 'score-bad'
}

const errorWidth = (count) => {
  return Math.round((count / maxError.value) * 100) + '%'
}

const goBack = () => router.back()

const handleExport = () => {
  window.open(exportPdf(lessonId.value), '_blank')
}

onMounted(async () => {
  try {
    const res = await getDetail(token(), lessonId.value)
    // 后端返回格式是 { code: 200, data: { ... } }
    detail.value = res.data?.data || res.data
    console.log('detail:', detail.value)
    // 计算最大错误数
    const errs = detail.value.report?.error_stats || {}
    if (Object.keys(errs).length) {
      maxError.value = Math.max(...Object.values(errs))
    }
  } catch (e) {
    console.error('Load detail error:', e)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.detail-page { min-height: 100vh; background: #f5f7fa; }
.topbar {
  background: #fff; padding: 0 20px; height: 56px;
  display: flex; align-items: center; justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08); position: sticky; top: 0; z-index: 10;
}
.topbar-left { display: flex; align-items: center; gap: 8px; }
.page-title { font-size: 16px; font-weight: 600; color: #333; }
.container { max-width: 900px; margin: 24px auto; padding: 0 16px; }
.loading { text-align: center; padding: 80px 0; color: #888; }
.report-header { background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 12px; padding: 28px; margin-bottom: 20px; color: #fff; }
.report-header h2 { margin: 0 0 12px; font-size: 22px; }
.header-stats { display: flex; gap: 24px; font-size: 14px; color: rgba(255,255,255,0.85); }
.section-card { background: #fff; border-radius: 12px; padding: 24px; margin-bottom: 16px; }
.section-title { font-size: 15px; font-weight: 600; color: #333; margin-bottom: 16px; }
.points-table { display: flex; flex-direction: column; gap: 12px; }
.point-row { display: flex; align-items: center; gap: 12px; }
.point-name { width: 120px; font-size: 14px; color: #555; flex-shrink: 0; }
.point-bar-wrap { flex: 1; background: #f0f0f0; border-radius: 4px; height: 10px; }
.point-bar { height: 100%; border-radius: 4px; transition: width 0.5s; }
.point-bar.good { background: #67c23a; }
.point-bar.mid { background: #e6a23c; }
.point-bar.bad { background: #f56c6c; }
.point-rate { width: 40px; text-align: right; font-size: 13px; font-weight: 600; }
.point-rate.good { color: #67c23a; }
.point-rate.mid { color: #e6a23c; }
.point-rate.bad { color: #f56c6c; }
.error-list { display: flex; flex-direction: column; gap: 12px; }
.error-item { display: flex; align-items: center; gap: 10px; }
.error-rank {
  width: 24px; height: 24px; background: #f56c6c; color: #fff;
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  font-size: 12px; font-weight: 700; flex-shrink: 0;
}
.error-rank.other { background: #909399; font-size: 10px; }
.error-type { width: 120px; font-size: 13px; color: #555; flex-shrink: 0; }
.error-bar-wrap { flex: 1; background: #f0f0f0; border-radius: 4px; height: 10px; }
.error-bar { height: 100%; background: #f56c6c; border-radius: 4px; }
.error-count { width: 50px; text-align: right; font-size: 13px; color: #f56c6c; font-weight: 600; }
.other-tip { font-size: 13px; color: #909399; margin-top: 8px; padding-top: 8px; border-top: 1px dashed #eee; }
.empty-tip { color: #aaa; font-size: 14px; text-align: center; padding: 16px 0; }
.code-list { display: flex; flex-direction: column; gap: 16px; }
.code-item { border: 1px solid #eee; border-radius: 10px; overflow: hidden; }
.code-header { background: #f5f7fa; padding: 10px 14px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.code-student { font-weight: 600; color: #333; font-size: 14px; }
.code-score { font-weight: 700; font-size: 14px; }
.code-score.score-excellent { color: #67c23a; }
.code-score.score-ok { color: #e6a23c; }
.code-score.score-bad { color: #f56c6c; }
.code-errors { display: flex; gap: 6px; flex-wrap: wrap; }
.code-etype { background: #fff0f0; color: #f56c6c; padding: 2px 8px; border-radius: 8px; font-size: 12px; }
.code-pre { background: #1e1e1e; color: #d4d4d4; padding: 14px; margin: 0; font-family: 'Courier New', Consolas, monospace; font-size: 12px; line-height: 1.7; overflow-x: auto; white-space: pre-wrap; word-break: break-all; }
.code-analysis { padding: 8px 14px; font-size: 13px; color: #666; background: #fafafa; line-height: 1.6; }
.section-card.suggest { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.section-card.suggest .section-title { color: #fff; }
.suggest-content { color: #fff; font-size: 14px; line-height: 1.9; }
.suggest-content :deep(.suggest-heading) {
  font-weight: 700; margin: 12px 0 6px; font-size: 15px;
}
.suggest-section { margin-bottom: 20px; }
.suggest-section:last-child { margin-bottom: 0; }
.suggest-subtitle { font-size: 14px; font-weight: 600; margin-bottom: 10px; display: flex; align-items: center; gap: 6px; }
.suggest-section p { font-size: 14px; line-height: 1.7; opacity: 0.95; margin: 0; }
.suggest-section ul { margin: 0; padding-left: 20px; }
.suggest-section li { font-size: 14px; line-height: 1.8; margin-bottom: 6px; opacity: 0.95; }
.suggest-section li:last-child { margin-bottom: 0; }
.suggest-tags { display: flex; flex-wrap: wrap; gap: 8px; }
.suggest-tag { background: rgba(255, 255, 255, 0.2); padding: 4px 12px; border-radius: 20px; font-size: 13px; }
.suggest-error { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 8px; font-size: 14px; }
.suggest-error:last-child { margin-bottom: 0; }
.error-name { font-weight: 500; }
.error-info { opacity: 0.9; }
.tiered-box { display: flex; flex-direction: column; gap: 10px; }
.tier-row { display: flex; gap: 10px; align-items: flex-start; }
.tier-badge { font-size: 13px; font-weight: 500; padding: 2px 8px; border-radius: 4px; flex-shrink: 0; }
.tier-badge.excellent { background: #52c41a; }
.tier-badge.medium { background: #faad14; }
.tier-badge.weak { background: #ff4d4f; }
.action-row { display: flex; gap: 12px; justify-content: center; margin-top: 24px; padding-bottom: 32px; }
</style>
