<template>
  <div class="submit-page">
    <div class="submit-card">
      <!-- 加载状态 -->
      <div v-if="loading" class="loading">
        <el-icon class="is-loading" :size="32"><Loading /></el-icon>
        <p>加载中...</p>
      </div>

      <!-- 提交页 -->
      <div v-else-if="lesson">
        <div class="card-top">
          <div class="lesson-title">📚 {{ lesson.title }}</div>
          <div class="lesson-tip">请认真阅读题目，完成后提交你的代码</div>
        </div>

        <!-- 知识点展示 -->
        <div v-if="lesson.points?.length" class="points-block">
          <div class="block-label">🎯 本节课知识点</div>
          <div class="points-list">
            <span v-for="p in lesson.points" :key="p" class="point-tag">{{ p }}</span>
          </div>
        </div>

        <!-- 题目 -->
        <div class="task-block">
          <div class="block-label">📋 编程任务</div>
          <div class="task-text">{{ lesson.task }}</div>
        </div>

        <!-- 提交表单 -->
        <div class="form-block">
          <div class="block-label">✍️ 提交你的代码</div>
          <el-form>
            <el-form-item label="学号">
              <el-input v-model="form.student_id" placeholder="请输入你的学号" maxlength="20" />
            </el-form-item>
            <el-form-item label="代码">
              <el-input
                v-model="form.code"
                type="textarea"
                :rows="12"
                placeholder="将你的C语言代码粘贴在此..."
                style="font-family: 'Courier New', Consolas, monospace; font-size: 13px"
                spellcheck="false"
              />
            </el-form-item>
          </el-form>

          <div class="submit-btn-row">
            <el-button
              type="primary"
              size="large"
              :loading="submitting"
              :disabled="!canSubmit"
              class="submit-btn"
              @click="handleSubmit"
            >
              {{ submitting ? '提交中...' : '🚀 提交代码' }}
            </el-button>
          </div>
        </div>
      </div>

      <!-- 错误状态 -->
      <div v-else class="error-state">
        <p>❌ {{ errorMsg || '课时不存在或提交已关闭' }}</p>
      </div>

      <!-- 提交成功 + AI评估结果 -->
      <div v-if="submitted" class="success-overlay">
        <div class="result-box">
          <div class="result-header">
            <div class="result-icon">{{ result.is_correct ? '✅' : '❌' }}</div>
            <h2>提交成功！</h2>
            <p>AI 即时评估已完成</p>
          </div>

          <div class="score-section">
            <span class="score-label">综合得分</span>
            <span class="score-num">{{ result.score }}</span>
            <span class="score-unit">/ 100</span>
          </div>

          <div class="eval-detail">
            <div class="eval-row" v-if="result.error_types?.length">
              <span class="eval-label">错误类型</span>
              <div class="error-tags">
                <el-tag v-for="et in result.error_types" :key="et" type="danger" size="large">{{ et }}</el-tag>
              </div>
            </div>
            <div class="eval-row" v-else>
              <span class="eval-label">评估结论</span>
              <el-tag type="success" size="large">答案正确</el-tag>
            </div>

            <div class="eval-block" v-if="result.analysis">
              <div class="eval-block-title">📝 分析说明</div>
              <div class="eval-block-text">{{ result.analysis }}</div>
            </div>

            <div class="eval-block" v-if="result.suggestion">
              <div class="eval-block-title">💡 改进建议</div>
              <div class="eval-block-text">{{ result.suggestion }}</div>
            </div>

            <!-- 具体错误列表 -->
            <div class="error-list" v-if="result.error_details?.length">
              <div class="eval-block-title">🔍 具体问题（{{ result.error_details.length }}处）</div>
              <div v-for="(err, idx) in result.error_details" :key="idx" class="error-item">
                <div class="error-item-header">
                  <span class="error-line-no" v-if="err.line_no">第{{ err.line_no }}行</span>
                  <span class="error-desc">{{ err.error_desc }}</span>
                </div>
                <div class="error-fix" v-if="err.fix_suggestion">✏️ {{ err.fix_suggestion }}</div>
              </div>
            </div>

            <div class="points-row" v-if="result.mastered_points?.length || result.unmastered_points?.length">
              <div class="points-col mastered" v-if="result.mastered_points?.length">
                <div class="points-col-title">✅ 已掌握</div>
                <span v-for="p in result.mastered_points" :key="p" class="point-item ok">{{ p }}</span>
              </div>
              <div class="points-col unmastered" v-if="result.unmastered_points?.length">
                <div class="points-col-title">⚠️ 待加强</div>
                <span v-for="p in result.unmastered_points" :key="p" class="point-item warn">{{ p }}</span>
              </div>
            </div>
          </div>

          <el-button type="primary" @click="resetForm" style="margin-top:16px;width:100%">继续提交（学号相同会覆盖）</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSubmitInfo, submitCode } from '../api'

const route = useRoute()
const lessonId = ref(Number(route.query.lesson_id || 0))
const lesson = ref(null)
const loading = ref(true)
const submitting = ref(false)
const submitted = ref(false)
const result = ref(null)
const errorMsg = ref('')

const form = ref({ student_id: '', code: '' })

const canSubmit = computed(() => form.value.student_id.trim() && form.value.code.trim())

onMounted(async () => {
  if (!lessonId.value) {
    errorMsg.value = '链接参数错误'
    loading.value = false
    return
  }
  try {
    const res = await getSubmitInfo(lessonId.value)
    lesson.value = res.data
  } catch {
    errorMsg.value = '课时不存在或提交已关闭'
  } finally {
    loading.value = false
  }
})

const handleSubmit = async () => {
  if (!canSubmit.value) {
    ElMessage.warning('请填写学号和代码')
    return
  }
  submitting.value = true
  try {
    const res = await submitCode({
      lesson_id: lessonId.value,
      student_id: form.value.student_id.trim(),
      code: form.value.code
    })
    result.value = res.data
    submitted.value = true
    if (res.data?.is_mock) {
      ElMessage.warning(res.data?.mock_reason || 'AI服务暂时不可用，当前为模拟评估结果')
    } else {
      ElMessage.success('提交成功！')
    }
  } catch {
    // 错误已拦截
  } finally {
    submitting.value = false
  }
}

const resetForm = () => {
  submitted.value = false
  result.value = null
}
</script>

<style scoped>
.submit-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #e8f4fd 0%, #f0f7ff 100%);
  padding: 20px;
}
.submit-card {
  max-width: 680px;
  margin: 0 auto;
  background: #fff;
  border-radius: 16px;
  padding: 32px;
  position: relative;
  box-shadow: 0 4px 20px rgba(0,0,0,0.08);
}
.loading { text-align: center; padding: 48px 0; color: #888; }
.loading p { margin-top: 12px; }
.error-state { text-align: center; padding: 48px 0; color: #f56c6c; }
.card-top { margin-bottom: 24px; }
.lesson-title { font-size: 22px; font-weight: 700; color: #333; margin-bottom: 6px; }
.lesson-tip { color: #888; font-size: 14px; }
.points-block, .task-block { margin-bottom: 20px; }
.block-label { font-size: 14px; color: #555; font-weight: 600; margin-bottom: 10px; }
.points-list { display: flex; flex-wrap: wrap; gap: 8px; }
.point-tag { background: #ecf5ff; color: #409eff; padding: 4px 12px; border-radius: 20px; font-size: 13px; }
.task-text { background: #f5f7fa; padding: 14px 16px; border-radius: 8px; font-family: 'Courier New', monospace; font-size: 14px; color: #333; line-height: 1.8; white-space: pre-wrap; }
.form-block { margin-top: 24px; }
.submit-btn-row { margin-top: 16px; }
.submit-btn { width: 100%; height: 48px; font-size: 16px; border-radius: 8px; }
.success-overlay {
  position: absolute; inset: 0; background: rgba(255,255,255,0.97);
  border-radius: 16px; overflow-y: auto;
  padding: 32px;
}
.result-box { max-width: 560px; margin: 0 auto; }
.result-header { text-align: center; margin-bottom: 24px; }
.result-icon { font-size: 56px; margin-bottom: 8px; }
.result-header h2 { font-size: 22px; color: #333; margin: 0 0 6px; }
.result-header p { color: #888; margin: 0; }
.score-section {
  text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px; margin-bottom: 20px;
}
.score-label { color: rgba(255,255,255,0.85); font-size: 14px; }
.score-num { font-size: 48px; font-weight: 800; color: #fff; margin: 0 6px; }
.score-unit { color: rgba(255,255,255,0.7); font-size: 14px; }
.eval-detail { }
.eval-row { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }
.eval-label { font-size: 14px; color: #666; font-weight: 600; }
.eval-block {
  background: #f8f9fb; border-radius: 10px; padding: 14px 16px; margin-bottom: 12px;
}
.eval-block-title { font-size: 13px; color: #555; font-weight: 600; margin-bottom: 6px; }
.eval-block-text { font-size: 14px; color: #444; line-height: 1.7; white-space: pre-wrap; }
.points-row { display: flex; gap: 12px; margin-top: 12px; }
.points-col { flex: 1; background: #f8f9fb; border-radius: 10px; padding: 12px; }
.points-col-title { font-size: 13px; font-weight: 600; margin-bottom: 8px; color: #555; }
.point-item {
  display: inline-block; font-size: 12px; padding: 3px 10px; border-radius: 12px; margin: 3px 4px 3px 0;
}
.point-item.ok { background: #e8f5e9; color: #2e7d32; }
.point-item.warn { background: #fff3e0; color: #e65100; }

/* 具体错误列表 */
.error-list { margin-bottom: 12px; }
.error-item {
  background: #fef3f0; border-left: 3px solid #f56c6c;
  border-radius: 8px; padding: 12px 14px; margin-bottom: 10px;
}
.error-item-header { display: flex; align-items: center; gap: 8px; margin-bottom: 4px; }
.error-line-no {
  background: #f56c6c; color: #fff; font-size: 11px; padding: 1px 8px;
  border-radius: 10px; font-weight: 600; white-space: nowrap;
}
.error-desc { font-size: 14px; color: #c0392b; font-weight: 500; line-height: 1.5; }
.error-fix {
  font-size: 13px; color: #666; line-height: 1.6; padding-left: 4px;
  border-top: 1px dashed #fdd; margin-top: 6px; padding-top: 6px;
}
</style>
