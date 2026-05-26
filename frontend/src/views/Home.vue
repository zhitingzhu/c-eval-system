<template>
  <div class="home-page">
    <!-- 顶部栏 -->
    <div class="topbar">
      <div class="topbar-left">
        <span class="logo">📚</span>
        <span class="app-name">C语言教学效果AI评估系统</span>
      </div>
      <div class="topbar-right">
        <span class="teacher-name">👤 {{ user?.name || '教师' }}</span>
        <el-button type="info" plain size="small" @click="goSettings">⚙ 设置</el-button>
        <el-button type="danger" plain size="small" @click="handleLogout">退出登录</el-button>
      </div>
    </div>

    <div class="container">
      <!-- 课程卡片 -->
      <div class="course-card">
        <div class="course-info">
          <h2>{{ course?.course_name || 'C语言程序设计' }}</h2>
          <span class="badge">24次课共48课时</span>
        </div>
        <el-button type="primary" @click="showNewLesson = true">+ 新建课时</el-button>
      </div>

      <!-- 课时列表 -->
      <div class="lesson-list">
        <div class="list-header">
          <span>课时列表</span>
          <span class="total">共 {{ lessons.length }} 个</span>
        </div>

        <div v-if="lessons.length === 0" class="empty">
          <p>暂无课时，点击上方「新建课时」开始</p>
        </div>

        <div
          v-for="(l, i) in lessons"
          :key="l.id"
          class="lesson-item"
        >
          <div class="lesson-index">{{ i + 1 }}</div>
          <div class="lesson-info">
            <div class="lesson-title">{{ l.title }}</div>
            <div class="lesson-meta">
              <span class="status-tag" :class="statusClass(l.status)">
                {{ l.status_text }}
              </span>
              <span v-if="l.class_time" class="class-time">📅 {{ l.class_time }}</span>
              <span v-else class="created">{{ l.created_at?.slice(0,10) }}</span>
              <span v-if="l.submit_num" class="submit-num">📝 {{ l.submit_num }}人提交</span>
            </div>
          </div>
          <div class="lesson-actions">
            <el-button
              v-if="l.status === 0"
              type="warning" size="small"
              @click="goConfig(l)"
            >配置评估</el-button>
            <el-button
              v-if="l.status === 1"
              type="warning" size="small"
              @click="goConfig(l)"
            >继续配置</el-button>
            <el-button
              v-if="l.status >= 1"
              type="primary" size="small"
              @click="goDashboard(l)"
            >查看报告</el-button>
            <el-button
              v-if="l.status === 1"
              type="success" size="small"
              :loading="evaluating === l.id"
              @click="handleEvaluate(l)"
            >触发评估</el-button>
            <el-button
              type="danger" size="small" plain
              @click="handleDelete(l)"
            >删除</el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 新建课时弹窗 -->
    <el-dialog v-model="showNewLesson" title="新建课时" width="480px" :close-on-click-modal="false">
      <el-form label-width="80px">
        <el-form-item label="课时名称">
          <el-input v-model="newLesson.title" placeholder="如：for循环基础" />
        </el-form-item>
        <el-form-item label="上课日期">
          <el-date-picker
            v-model="newLesson.date"
            type="date"
            placeholder="选择上课日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="上课节次">
          <el-select v-model="newLesson.period" placeholder="选择上课节次" style="width: 100%;">
            <el-option label="第1-2节" value="第1-2节" />
            <el-option label="第2-4节" value="第2-4节" />
            <el-option label="第3-4节" value="第3-4节" />
            <el-option label="第5-6节" value="第5-6节" />
            <el-option label="第7-8节" value="第7-8节" />
            <el-option label="第9-10节" value="第9-10节" />
          </el-select>
        </el-form-item>
        <el-form-item label="班级人数">
          <el-input-number v-model="newLesson.total_students" :min="1" :max="200" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showNewLesson = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleNewLesson">创建并配置</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getCourses, getLessons, logout, triggerEvaluate, deleteLesson } from '../api'

const router = useRouter()
const user = ref(JSON.parse(localStorage.getItem('user') || '{}'))
const course = ref({})
const lessons = ref([])
const showNewLesson = ref(false)
const saving = ref(false)
const evaluating = ref(null)

// 星期映射
const weekDayMap = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']

// 新课时数据结构
const newLesson = ref({
  title: '',
  date: '',
  period: '',
  total_students: 48
})

const token = () => localStorage.getItem('token')

onMounted(async () => {
  try {
    const res = await getCourses(token())
    if (res.data.length > 0) {
      course.value = res.data[0]
      await loadLessons()
    }
  } catch {}
})

const loadLessons = async () => {
  const lr = await getLessons(token(), course.value.id)
  lessons.value = lr.data || []
}

const statusClass = (s) => ['gray', 'yellow', 'green'][s] || 'gray'

const goConfig = (l) => {
  router.push(`/lesson/config?id=${l.id}`)
}

const goDashboard = (l) => {
  if (l.status === 1) {
    ElMessage.warning('请先触发评估，生成报告后再查看')
    return
  }
  router.push(`/report/dashboard?id=${l.id}`)
}

const goSettings = () => {
  router.push('/settings')
}

const getWeekDay = (dateStr) => {
  const d = new Date(dateStr)
  return weekDayMap[d.getDay()]
}

const handleNewLesson = async () => {
  if (!newLesson.value.title.trim()) {
    ElMessage.warning('请输入课时名称')
    return
  }

  // 组装完整的上课时间字符串
  let classTime = ''
  if (newLesson.value.date) {
    classTime = newLesson.value.date
    classTime += ' ' + getWeekDay(newLesson.value.date)
    if (newLesson.value.period) {
      classTime += ' ' + newLesson.value.period
    }
  }

  saving.value = true
  try {
    const params = new URLSearchParams({
      token: token(),
      course_id: course.value.id,
      title: newLesson.value.title,
      points: '[]',
      task: '',
      total_students: newLesson.value.total_students
    })
    // 如果有上课时间，追加到参数
    if (classTime) {
      params.append('class_time', classTime)
    }
    const res = await fetch(`http://localhost:8765/api/lesson/save?${params}`, { method: 'POST' })
    const d = await res.json()
    showNewLesson.value = false
    newLesson.value = { title: '', date: '', period: '', total_students: 48 }
    if (d.code === 200) {
      router.push(`/lesson/config?id=${d.data.id}`)
    }
  } catch {
    ElMessage.error('创建失败')
  } finally {
    saving.value = false
  }
}

const handleEvaluate = async (l) => {
  try {
    await ElMessageBox.confirm('确认对该课时所有提交进行AI评估？', '批量评估', {
      confirmButtonText: '确认', cancelButtonText: '取消', type: 'warning'
    })
    evaluating.value = l.id
    const res = await triggerEvaluate(token(), l.id)
    evaluating.value = null
    if (res.code === 200) {
      ElMessage.success('评估完成！')
      await loadLessons()
      router.push(`/report/dashboard?id=${l.id}`)
    } else {
      ElMessage.error(res.msg || '评估失败')
    }
  } catch {
    evaluating.value = null
  }
}

const handleDelete = async (l) => {
  try {
    await ElMessageBox.confirm(`确定要删除课时「${l.title}」吗？\n\n这将同时删除该课时的所有提交记录和评估报告，此操作不可恢复！`, '删除确认', {
      confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning', confirmButtonClass: 'el-button--danger'
    })
    const res = await deleteLesson(token(), l.id)
    if (res.code === 200) {
      ElMessage.success('删除成功')
      await loadLessons()
    } else {
      ElMessage.error(res.msg || '删除失败')
    }
  } catch {}
}

const handleLogout = async () => {
  try {
    await logout(token())
  } catch {}
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  router.push('/login')
}
</script>

<style scoped>
.home-page { min-height: 100vh; background: #f0f2f5; }
.topbar {
  background: #fff;
  padding: 0 24px;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  position: sticky;
  top: 0;
  z-index: 10;
}
.topbar-left { display: flex; align-items: center; gap: 8px; }
.app-name { font-size: 16px; font-weight: 600; color: #333; }
.topbar-right { display: flex; align-items: center; gap: 12px; }
.teacher-name { color: #666; font-size: 14px; }
.container { max-width: 900px; margin: 24px auto; padding: 0 16px; }
.course-card {
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}
.course-info h2 { color: #fff; margin: 0 0 4px; font-size: 20px; }
.course-info .badge { background: rgba(255,255,255,0.2); color: #fff; padding: 2px 10px; border-radius: 12px; font-size: 13px; }
.course-card .el-button { background: #fff; color: #667eea; border: none; font-weight: 600; }
.list-header { font-size: 15px; color: #333; font-weight: 600; margin-bottom: 12px; display: flex; justify-content: space-between; }
.total { font-weight: 400; color: #888; font-size: 13px; }
.lesson-item {
  background: #fff;
  border-radius: 10px;
  padding: 16px 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  transition: box-shadow 0.2s;
}
.lesson-item:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.lesson-index { width: 32px; height: 32px; border-radius: 50%; background: #667eea; color: #fff; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 14px; flex-shrink: 0; }
.lesson-info { flex: 1; min-width: 0; }
.lesson-title { font-size: 15px; color: #333; font-weight: 500; margin-bottom: 6px; }
.lesson-meta { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.status-tag { padding: 2px 10px; border-radius: 10px; font-size: 12px; }
.status-tag.gray { background: #f0f0f0; color: #888; }
.status-tag.yellow { background: #fffbe6; color: #e6a23c; }
.status-tag.green { background: #e8f8ee; color: #67c23a; }
.class-time { color: #667eea; font-size: 12px; background: #f0f4ff; padding: 2px 8px; border-radius: 6px; }
.created { color: #aaa; font-size: 12px; }
.submit-num { color: #67c23a; font-size: 12px; }
.lesson-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.empty { text-align: center; padding: 48px 0; color: #aaa; }
</style>
