<template>
  <div class="settings-page">
    <div class="topbar">
      <div class="topbar-left">
        <span class="back-btn" @click="goBack">← 返回</span>
        <span class="page-title">系统设置</span>
      </div>
    </div>

    <div class="container">
      <el-card class="config-card">
        <template #header>
          <div class="card-header">
            <span class="title">🤖 AI 评估配置</span>
            <el-tag type="success" size="small">通义千问已启用</el-tag>
          </div>
        </template>

        <div class="config-form">
          <el-form label-width="100px">
            <el-form-item label="状态">
              <el-switch v-model="form.qwen_enabled" @change="handleToggle" />
              <div class="form-tip">关闭后将停用 AI 评估功能</div>
            </el-form-item>

            <el-form-item label="API密钥">
              <el-input
                v-model="form.qwen_api_key"
                type="password"
                :disabled="!form.qwen_enabled"
                placeholder="请输入通义千问API密钥"
                show-password
              />
              <div class="form-tip">
                密钥获取：访问 <a href="https://dashscope.console.aliyun.com/" target="_blank" class="link">阿里云百炼平台</a>
              </div>
            </el-form-item>

            <el-form-item label="模型选择">
              <el-select v-model="form.model_name" :disabled="!form.qwen_enabled">
                <el-option label="qwen-turbo（推荐）" value="qwen-turbo" />
                <el-option label="qwen-plus" value="qwen-plus" />
                <el-option label="qwen-max" value="qwen-max" />
              </el-select>
              <div class="form-tip">qwen-turbo 速度快成本低，推荐日常使用</div>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="handleSave" :loading="saving">保存配置</el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()

const form = ref({
  qwen_enabled: true,
  qwen_api_key: '',
  model_name: 'qwen-turbo'
})

const saving = ref(false)

onMounted(async () => {
  await loadSettings()
})

const loadSettings = async () => {
  try {
    const res = await fetch('http://localhost:8765/api/settings/get')
    const d = await res.json()
    if (d.code === 200 && d.data) {
      form.value.qwen_enabled = d.data.qwen_enabled === 'true'
      form.value.qwen_api_key = d.data.qwen_api_key || ''
      form.value.model_name = d.data.model_name || 'qwen-turbo'
    }
  } catch (e) {
    console.error(e)
  }
}

const handleToggle = async (val) => {
  try {
    await fetch(`http://localhost:8765/api/settings/save?key=qwen_enabled&value=${val}`, {
      method: 'POST'
    })
  } catch (e) {}
}

const handleSave = async () => {
  saving.value = true
  try {
    await fetch(`http://localhost:8765/api/settings/save?key=model_name&value=${form.value.model_name}`, { method: 'POST' })
    await fetch(`http://localhost:8765/api/settings/save?key=qwen_enabled&value=${form.value.qwen_enabled}`, { method: 'POST' })
    await fetch(`http://localhost:8765/api/settings/save?key=qwen_api_key&value=${form.value.qwen_api_key}`, { method: 'POST' })
    ElMessage.success('配置已保存')
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

const goBack = () => {
  router.push('/')
}
</script>

<style scoped>
.settings-page { min-height: 100vh; background: #f0f2f5; }
.topbar { background: #fff; padding: 0 24px; height: 56px; display: flex; align-items: center; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
.topbar-left { display: flex; align-items: center; gap: 12px; }
.back-btn { cursor: pointer; color: #667eea; font-size: 15px; }
.back-btn:hover { text-decoration: underline; }
.page-title { font-size: 16px; font-weight: 600; color: #333; }
.container { max-width: 700px; margin: 24px auto; padding: 0 16px; }
.config-card { margin-bottom: 20px; }
.card-header { display: flex; align-items: center; justify-content: space-between; }
.title { font-size: 16px; font-weight: 600; }
.config-form { padding: 8px 0; }
.form-tip { color: #999; font-size: 12px; margin-top: 4px; }
.link { color: #667eea; text-decoration: none; }
.link:hover { text-decoration: underline; }
</style>