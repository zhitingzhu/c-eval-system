<template>
  <div class="config-page">
    <!-- 顶部栏 -->
    <div class="topbar">
      <div class="topbar-left">
        <el-button text @click="$router.push('/home')">← 返回</el-button>
        <span class="page-title">课时评估配置</span>
      </div>
    </div>

    <div class="container">
      <div class="form-card">
        <!-- 课题 -->
        <div class="form-section">
          <h3>📝 课时基本信息</h3>
          <el-form label-width="100px">
            <el-form-item label="所属课程">
              <el-input :model-value="courseName" disabled />
            </el-form-item>
            <el-form-item label="课时名称">
              <el-input v-model="form.title" placeholder="如：for循环基础" />
            </el-form-item>
            <el-form-item label="班级总人数">
              <el-input-number v-model="form.total_students" :min="1" :max="300" />
            </el-form-item>
          </el-form>
        </div>

        <!-- 知识点 -->
        <div class="form-section">
          <h3>🎯 知识点配置 <span class="sub">（学生提交代码时，AI会对照这些知识点评估）</span></h3>
          <div class="points-box">
            <div v-for="(p, i) in form.points" :key="i" class="point-item">
              <span class="point-num">{{ i + 1 }}</span>
              <el-input v-model="form.points[i]" placeholder="如：for循环语法" />
              <el-button type="danger" text @click="removePoint(i)">✕</el-button>
            </div>
            <el-button type="primary" plain @click="addPoint">+ 添加知识点</el-button>
          </div>
        </div>

        <!-- 课堂题目 -->
        <div class="form-section">
          <h3>📋 编程任务</h3>
          <el-input
            v-model="form.task"
            type="textarea"
            :rows="4"
            placeholder="如：使用for循环求1~10的累加和并输出结果"
            style="font-family: 'Courier New', monospace"
          />
        </div>

        <!-- 保存 -->
        <div class="form-actions">
          <el-button type="primary" size="large" :loading="saving" @click="handleSave">
            💾 保存配置
          </el-button>
          <el-button
            v-if="lessonId && form.status > 0"
            type="success"
            size="large"
            :loading="generating"
            @click="handleGenerateLink"
          >
            🔗 生成提交入口
          </el-button>
        </div>

        <!-- 提交入口 -->
        <div v-if="submitLink" class="link-box">
          <h3>📎 学生提交入口</h3>
          <p class="link-desc">复制下方链接或扫码，发给学生提交代码</p>
          <div class="link-row">
            <el-input :model-value="submitLink" readonly />
            <el-button type="primary" @click="copyLink">复制链接</el-button>
          </div>
          <div class="qr-box">
            <canvas ref="qrCanvas"></canvas>
            <p class="qr-tip">手机扫码提交</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getLessonDetail, saveLesson, getSubmitToken } from '../api'
import QRCode from 'qrcode'

const router = useRouter()
const route = useRoute()
const lessonId = ref(route.query.id ? Number(route.query.id) : 0)
const token = () => localStorage.getItem('token')

const form = ref({
  title: '',
  points: ['', ''],
  task: '',
  total_students: 30,
  status: 0,
  course_id: 0
})
const courseName = ref('C语言程序设计')
const saving = ref(false)
const generating = ref(false)
const submitLink = ref('')
const qrCanvas = ref()

onMounted(async () => {
  if (lessonId.value) {
    try {
      const res = await getLessonDetail(token(), lessonId.value)
      const d = res.data
      form.value = {
        title: d.title,
        points: Array.isArray(d.points) ? d.points : [],
        task: d.task || '',
        total_students: d.total_students || 30,
        status: d.status || 0,
        course_id: d.course_id
      }
      if (form.value.points.length === 0) form.value.points = ['', '']
    } catch {}
  }
})

const addPoint = () => { form.value.points.push('') }
const removePoint = (i) => { form.value.points.splice(i, 1) }

const handleSave = async () => {
  if (!form.value.title.trim()) { ElMessage.warning('请输入课时名称'); return }
  const points = form.value.points.filter(p => p.trim())
  saving.value = true
  try {
    const params = {
      lesson_id: lessonId.value,
      course_id: form.value.course_id || 1,
      title: form.value.title,
      points: JSON.stringify(points),
      task: form.value.task,
      total_students: form.value.total_students
    }
    const res = await saveLesson(params)
    if (lessonId.value === 0 && res.data?.id) {
      lessonId.value = res.data.id
    }
    ElMessage.success('保存成功！')
    form.value.status = 1
  } catch {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

const handleGenerateLink = async () => {
  if (!lessonId.value) { ElMessage.warning('请先保存'); return }
  generating.value = true
  try {
    const res = await getSubmitToken(token(), lessonId.value)
    const submitToken = res.data?.token || String(lessonId.value)
    const base = window.location.origin + window.location.pathname.replace('/lesson/config', '')
    submitLink.value = `${window.location.origin}/submit?lesson_id=${lessonId.value}`
    await nextTick()
    if (qrCanvas.value) {
      QRCode.toCanvas(qrCanvas.value, submitLink.value, { width: 160, margin: 2 })
    }
  } catch (err) {
    console.error('生成提交入口失败:', err)
    const msg = err?.response?.data?.msg || err?.message || JSON.stringify(err)
    ElMessage.error('生成失败: ' + msg)
  } finally {
    generating.value = false
  }
}

const copyLink = () => {
  navigator.clipboard.writeText(submitLink.value).then(() => ElMessage.success('已复制到剪贴板'))
}
</script>

<style scoped>
.config-page { min-height: 100vh; background: #f0f2f5; }
.topbar {
  background: #fff; padding: 0 20px; height: 56px;
  display: flex; align-items: center; justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08); position: sticky; top: 0; z-index: 10;
}
.topbar-left { display: flex; align-items: center; gap: 8px; }
.page-title { font-size: 16px; font-weight: 600; color: #333; }
.container { max-width: 760px; margin: 24px auto; padding: 0 16px; }
.form-card { background: #fff; border-radius: 12px; padding: 32px; }
.form-section { margin-bottom: 32px; }
.form-section h3 { font-size: 15px; color: #333; margin: 0 0 16px; }
.sub { font-size: 12px; color: #aaa; font-weight: 400; }
.points-box { display: flex; flex-direction: column; gap: 10px; }
.point-item { display: flex; align-items: center; gap: 8px; }
.point-num { width: 24px; height: 24px; border-radius: 50%; background: #667eea; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 700; flex-shrink: 0; }
.form-actions { display: flex; gap: 12px; margin-top: 8px; }
.link-box { margin-top: 32px; padding-top: 24px; border-top: 1px solid #eee; }
.link-box h3 { margin: 0 0 8px; }
.link-desc { color: #888; font-size: 13px; margin-bottom: 12px; }
.link-row { display: flex; gap: 8px; }
.qr-box { margin-top: 16px; text-align: center; }
.qr-tip { font-size: 12px; color: #aaa; margin-top: 8px; }
</style>
