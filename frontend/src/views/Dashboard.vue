<template>
  <div class="dashboard-page">
    <!-- 顶部栏 -->
    <div class="topbar">
      <div class="topbar-left">
        <el-button text @click="$router.push('/home')">← 返回</el-button>
        <span class="page-title">📊 评估总览</span>
      </div>
      <div class="topbar-right">
        <el-button type="primary" plain @click="goDetail">详细报告 →</el-button>
      </div>
    </div>

    <div class="container">
      <!-- 加载 -->
      <div v-if="loading" class="loading">
        <el-icon class="is-loading" :size="40"><Loading /></el-icon>
        <p>加载评估数据...</p>
      </div>

      <div v-else>
        <!-- KPI卡片 -->
        <div class="kpi-row">
          <div class="kpi-card blue">
            <div class="kpi-icon">🎯</div>
            <div class="kpi-info">
              <div class="kpi-value">{{ data.master_rate || '0%' }}</div>
              <div class="kpi-label">班级掌握率</div>
            </div>
          </div>
          <div class="kpi-card green">
            <div class="kpi-icon">📋</div>
            <div class="kpi-info">
              <div class="kpi-value">{{ data.submit_num || 0 }} / {{ data.total_num || 0 }}</div>
              <div class="kpi-label">已提交/全班人数</div>
            </div>
          </div>
          <div class="kpi-card orange">
            <div class="kpi-icon">📈</div>
            <div class="kpi-info">
              <div class="kpi-value">{{ data.avg_score || 0 }}</div>
              <div class="kpi-label">班级平均分</div>
            </div>
          </div>
          <div class="kpi-card purple">
            <div class="kpi-icon">🏆</div>
            <div class="kpi-info">
              <div class="kpi-value">{{ data.submit_num || 0 }}</div>
              <div class="kpi-label">有效提交数</div>
            </div>
          </div>
        </div>

        <!-- 图表区 -->
        <div class="charts-row">
          <!-- 知识点掌握柱状图 -->
          <div class="chart-card">
            <div class="chart-title">🎯 知识点掌握率</div>
            <div ref="barChartRef" class="chart-box"></div>
          </div>
          <!-- 错误类型饼图 -->
          <div class="chart-card">
            <div class="chart-title">⚠️ 错误类型分布</div>
            <div ref="pieChartRef" class="chart-box"></div>
          </div>
        </div>

        <!-- 等级分布 -->
        <div class="chart-card" style="margin-top: 16px">
          <div class="chart-title">📊 等级分布</div>
          <div ref="distChartRef" class="chart-box"></div>
        </div>

        <!-- AI教学建议 -->
        <div class="suggestion-card">
          <div class="chart-title">💡 AI教学建议</div>
          <div class="suggestion-content" v-if="formattedSuggestion">
            <div class="suggestion-section">
              <div class="section-title">📊 整体评估</div>
              <p>{{ formattedSuggestion.evaluation }}</p>
            </div>
            <div class="suggestion-section">
              <div class="section-title">🎯 薄弱知识点</div>
              <div class="tag-list">
                <span v-for="(point, idx) in formattedSuggestion.weak_points" :key="idx" class="tag">{{ point }}</span>
              </div>
            </div>
            <div class="suggestion-section">
              <div class="section-title">⚠️ 高频错误</div>
              <div v-for="(error, idx) in formattedSuggestion.top_errors" :key="idx" class="error-item">
                <span class="error-type">{{ error.error_type }}</span>
                <span class="error-desc">（{{ error.percentage }}%）{{ error.cause }}</span>
              </div>
            </div>
            <div class="suggestion-section">
              <div class="section-title">💡 教学建议</div>
              <ul>
                <li v-for="(suggestion, idx) in formattedSuggestion.suggestions" :key="idx">{{ idx + 1 }}. {{ suggestion }}</li>
              </ul>
            </div>
            <div class="suggestion-section">
              <div class="section-title">🎓 分层建议</div>
              <div class="tiered-section">
                <div class="tier-item">
                  <span class="tier-label excellent">优秀学生</span>
                  <span class="tier-desc">{{ formattedSuggestion.分层建议?.优秀学生 }}</span>
                </div>
                <div class="tier-item">
                  <span class="tier-label medium">中等学生</span>
                  <span class="tier-desc">{{ formattedSuggestion.分层建议?.中等学生 }}</span>
                </div>
                <div class="tier-item">
                  <span class="tier-label weak">薄弱学生</span>
                  <span class="tier-desc">{{ formattedSuggestion.分层建议?.薄弱学生 }}</span>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="suggestion-text">{{ data.ai_suggest || '暂无建议，请先触发AI评估' }}</div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-row">
          <el-button type="primary" size="large" @click="goDetail">查看详细报告 →</el-button>
          <el-button size="large" @click="handleExport">📄 导出PDF报告</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getDashboard, exportPdf } from '../api'

const router = useRouter()
const route = useRoute()
const lessonId = ref(Number(route.query.id || 0))

const loading = ref(true)
const data = ref({})
const barChartRef = ref()
const pieChartRef = ref()
const distChartRef = ref()
const token = () => localStorage.getItem('token')

const PIE_COLORS = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4']

const formattedSuggestion = computed(() => {
  const aiSuggest = data.value.ai_suggest
  if (!aiSuggest) return null
  try {
    if (typeof aiSuggest === 'string') {
      return JSON.parse(aiSuggest)
    }
    return aiSuggest
  } catch {
    return null
  }
})

const drawCharts = () => {
  // 知识点柱状图
  if (barChartRef.value) {
    const pts = data.value.point_stats || {}
    const names = Object.keys(pts)
    const values = names.map(n => parseInt(pts[n]) || 0)
    const bar = echarts.init(barChartRef.value)
    bar.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 10, right: 10, bottom: 10, top: 10, containLabel: true },
      xAxis: { type: 'category', data: names, axisLabel: { fontSize: 11, rotate: 20 }, triggerEvent: true },
      yAxis: { type: 'value', max: 100, axisLabel: { formatter: '{value}%' } },
      series: [{
        type: 'bar',
        data: values,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#667eea' }, { offset: 1, color: '#764ba2' }
          ]),
          borderRadius: [4, 4, 0, 0]
        },
        barMaxWidth: 40
      }]
    })
    window.addEventListener('resize', () => bar.resize())
  }

  // 饼图
  if (pieChartRef.value) {
    const errs = data.value.error_stats || {}
    const entries = Object.entries(errs)
    if (entries.length === 0) {
      pieChartRef.value.innerHTML = '<p style="text-align:center;color:#aaa;padding-top:40px">暂无错误数据</p>'
    } else {
      const pie = echarts.init(pieChartRef.value)
      pie.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
        legend: { bottom: 0, textStyle: { fontSize: 12 } },
        series: [{
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['50%', '45%'],
          label: { fontSize: 12 },
          data: entries.map(([name, value], i) => ({ name, value, itemStyle: { color: PIE_COLORS[i % PIE_COLORS.length] } }))
        }]
      })
      window.addEventListener('resize', () => pie.resize())
    }
  }

  // 等级分布
  if (distChartRef.value) {
    const dist = data.value.score_distribution || {}
    const levels = Object.keys(dist)
    const vals = levels.map(l => dist[l])
    const colors = ['#f56c6c', '#e6a23c', '#67c23a', '#409eff']
    if (levels.length === 0) {
      distChartRef.value.innerHTML = '<p style="text-align:center;color:#aaa;padding-top:40px">暂无分布数据</p>'
    } else {
      const dc = echarts.init(distChartRef.value)
      dc.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 10, right: 10, bottom: 10, top: 10, containLabel: true },
        xAxis: { type: 'category', data: levels, axisLabel: { fontSize: 11 } },
        yAxis: { type: 'value' },
        series: [{
          type: 'bar',
          data: vals.map((v, i) => ({ value: v, itemStyle: { color: colors[i % colors.length], borderRadius: [4, 4, 0, 0] } })),
          barMaxWidth: 60
        }]
      })
      window.addEventListener('resize', () => dc.resize())
    }
  }
}

onMounted(async () => {
  try {
    const res = await getDashboard(token(), lessonId.value)
    // 后端返回格式是 { code: 200, data: { ... } }
    data.value = res.data?.data || res.data
  } catch {} finally {
    loading.value = false
    await nextTick()
    drawCharts()
  }
})

const goDetail = () => router.push(`/report/detail?id=${lessonId.value}`)

const handleExport = () => {
  window.open(exportPdf(lessonId.value), '_blank')
}
</script>

<style scoped>
.dashboard-page { min-height: 100vh; background: #f0f2f5; }
.topbar {
  background: #fff; padding: 0 20px; height: 56px;
  display: flex; align-items: center; justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08); position: sticky; top: 0; z-index: 10;
}
.topbar-left { display: flex; align-items: center; gap: 8px; }
.page-title { font-size: 16px; font-weight: 600; color: #333; }
.container { max-width: 960px; margin: 24px auto; padding: 0 16px; }
.loading { text-align: center; padding: 80px 0; color: #888; }
.loading p { margin-top: 12px; }
.kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 20px; }
.kpi-card { background: #fff; border-radius: 12px; padding: 20px; display: flex; align-items: center; gap: 14px; }
.kpi-card.blue { border-left: 4px solid #667eea; }
.kpi-card.green { border-left: 4px solid #67c23a; }
.kpi-card.orange { border-left: 4px solid #e6a23c; }
.kpi-card.purple { border-left: 4px solid #9a60b4; }
.kpi-icon { font-size: 28px; }
.kpi-value { font-size: 22px; font-weight: 700; color: #333; }
.kpi-label { font-size: 12px; color: #888; margin-top: 4px; }
.charts-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card { background: #fff; border-radius: 12px; padding: 20px; }
.chart-title { font-size: 15px; font-weight: 600; color: #333; margin-bottom: 16px; }
.chart-box { height: 240px; }
.suggestion-card { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 12px; padding: 20px; margin-top: 16px; }
.suggestion-card .chart-title { color: #fff; margin-bottom: 16px; }
.suggestion-text { color: #fff; font-size: 14px; line-height: 1.8; }
.suggestion-content { color: #fff; }
.suggestion-section { margin-bottom: 20px; }
.suggestion-section:last-child { margin-bottom: 0; }
.suggestion-section .section-title { font-size: 14px; font-weight: 600; margin-bottom: 10px; display: flex; align-items: center; gap: 6px; }
.suggestion-section p { font-size: 14px; line-height: 1.7; opacity: 0.95; }
.suggestion-section ul { margin: 0; padding-left: 20px; }
.suggestion-section li { font-size: 14px; line-height: 1.8; margin-bottom: 6px; opacity: 0.95; }
.suggestion-section li:last-child { margin-bottom: 0; }
.tag-list { display: flex; flex-wrap: wrap; gap: 8px; }
.tag-list .tag { background: rgba(255, 255, 255, 0.2); padding: 4px 12px; border-radius: 20px; font-size: 13px; }
.error-item { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 8px; font-size: 14px; }
.error-item:last-child { margin-bottom: 0; }
.error-type { font-weight: 500; }
.error-desc { opacity: 0.9; }
.tiered-section { display: flex; flex-direction: column; gap: 10px; }
.tier-item { display: flex; gap: 10px; align-items: flex-start; }
.tier-label { font-size: 13px; font-weight: 500; padding: 2px 8px; border-radius: 4px; flex-shrink: 0; }
.tier-label.excellent { background: #52c41a; }
.tier-label.medium { background: #faad14; }
.tier-label.weak { background: #ff4d4f; }
.tier-desc { font-size: 14px; line-height: 1.6; opacity: 0.95; flex: 1; }
.action-row { display: flex; gap: 12px; margin-top: 20px; }
@media (max-width: 640px) {
  .kpi-row { grid-template-columns: 1fr 1fr; }
  .charts-row { grid-template-columns: 1fr; }
}
</style>
