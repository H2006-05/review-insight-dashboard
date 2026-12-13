<script setup>
import { computed, onMounted, ref } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import {
  ChatDotRound,
  DataAnalysis,
  Document,
  Files,
  Histogram,
  Lightning,
  Refresh,
  Search,
  TrendCharts,
} from '@element-plus/icons-vue'

const api = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1' })
const page = ref('overview')
const activeTool = ref('batch')
const apiOnline = ref(false)
const loading = ref(false)
const keywordLoading = ref(false)
const sentimentLoading = ref(false)
const reportLoading = ref(false)
const dashboard = ref({ total_batches: 0, total_comments: 0, positive_count: 0, negative_count: 0, neutral_count: 0, recent_batches: [] })
const batches = ref([])
const keywordText = ref('酒店位置很好，出门就是地铁站，交通方便。房间干净整洁，床品舒适，服务人员也很热情。')
const keywordResults = ref([])
const sentimentText = ref('房间干净整洁，工作人员服务很热情，下次还会再来。')
const sentimentResult = ref(null)
const sentimentMetrics = ref(null)
const batchTitle = ref('酒店评论体验分析')
const batchText = ref('位置很好，出门就是地铁站，交通很方便。\n房间干净整洁，床品很舒服，服务也很热情。\n卫生做得不好，床单有污渍，房间还有异味。\n隔音太差，整晚都能听到走廊声音，休息得很差。')
const currentBatch = ref(null)
const currentReport = ref(null)

const stats = computed(() => [
  { label: '分析任务', value: dashboard.value.total_batches, unit: '批', icon: Files, tone: 'teal' },
  { label: '已分析评论', value: dashboard.value.total_comments, unit: '条', icon: ChatDotRound, tone: 'blue' },
  { label: '正向评价', value: dashboard.value.positive_count, unit: '条', icon: TrendCharts, tone: 'green' },
  { label: '负向评价', value: dashboard.value.negative_count, unit: '条', icon: Histogram, tone: 'coral' },
])

const positivePercent = computed(() => {
  if (!dashboard.value.total_comments) return 0
  return Math.round((dashboard.value.positive_count / dashboard.value.total_comments) * 100)
})

function dateText(value) {
  return new Date(value).toLocaleString('zh-CN', { hour12: false })
}

function errorText(error) {
  return error?.response?.data?.detail || error?.message || '请求失败，请检查后端服务。'
}

async function refreshData() {
  try {
    const [health, summary, history] = await Promise.all([api.get('/health'), api.get('/dashboard'), api.get('/batches')])
    apiOnline.value = health.data.status === 'ok'
    dashboard.value = summary.data
    batches.value = history.data
  } catch (error) {
    apiOnline.value = false
    ElMessage.error(errorText(error))
  }
}

async function extractKeywords() {
  if (!keywordText.value.trim()) return ElMessage.warning('请先输入评论文本。')
  keywordLoading.value = true
  try {
    const response = await api.post('/keywords/extract', { texts: [keywordText.value] })
    keywordResults.value = response.data.keywords
  } catch (error) {
    ElMessage.error(errorText(error))
  } finally {
    keywordLoading.value = false
  }
}

async function classifySentiment() {
  if (!sentimentText.value.trim()) return ElMessage.warning('请先输入评论文本。')
  sentimentLoading.value = true
  try {
    const response = await api.post('/sentiment/predict', { texts: [sentimentText.value] })
    sentimentResult.value = response.data.results[0]
    sentimentMetrics.value = { ...response.data.evaluation, data_source: response.data.data_source }
  } catch (error) {
    ElMessage.error(errorText(error))
  } finally {
    sentimentLoading.value = false
  }
}

async function runBatch() {
  const texts = batchText.value.split(/\r?\n/).map((text) => text.trim()).filter(Boolean)
  if (!texts.length) return ElMessage.warning('请至少输入一条评论，每行一条。')
  if (texts.length > 100) return ElMessage.warning('单次最多分析 100 条评论。')
  loading.value = true
  currentReport.value = null
  try {
    const response = await api.post('/analysis/batches', { title: batchTitle.value || '评论分析', texts })
    currentBatch.value = response.data
    await refreshData()
    ElMessage.success('分析完成，结果已保存。')
  } catch (error) {
    ElMessage.error(errorText(error))
  } finally {
    loading.value = false
  }
}

async function generateReport(batch = currentBatch.value) {
  if (!batch) return ElMessage.warning('请先完成一批评论分析。')
  reportLoading.value = true
  try {
    const response = await api.post('/reports/generate', { batch_id: batch.id })
    currentReport.value = response.data
    page.value = 'workspace'
    activeTool.value = 'batch'
    ElMessage.success('分析报告已生成。')
  } catch (error) {
    ElMessage.error(errorText(error))
  } finally {
    reportLoading.value = false
  }
}

async function openBatch(batch) {
  try {
    const response = await api.get('/batches/' + batch.id)
    currentBatch.value = response.data
    currentReport.value = null
    page.value = 'workspace'
    activeTool.value = 'batch'
  } catch (error) {
    ElMessage.error(errorText(error))
  }
}

function labelName(label) {
  return { positive: '正向', negative: '负向', neutral: '中性' }[label] || label
}

onMounted(refreshData)
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand-lockup">
        <div class="brand-mark"><el-icon><DataAnalysis /></el-icon></div>
        <div><strong>评论洞察台</strong><span>Review Intelligence</span></div>
      </div>

      <div class="nav-caption">工作区</div>
      <button class="nav-item" :class="{ active: page === 'overview' }" @click="page = 'overview'">
        <el-icon><TrendCharts /></el-icon><span>数据总览</span>
      </button>
      <button class="nav-item" :class="{ active: page === 'workspace' }" @click="page = 'workspace'">
        <el-icon><Lightning /></el-icon><span>分析工作台</span>
      </button>
      <button class="nav-item" :class="{ active: page === 'history' }" @click="page = 'history'">
        <el-icon><Document /></el-icon><span>任务记录</span>
      </button>

      <div class="sidebar-bottom">
        <div class="method-badge"><span class="status-dot" :class="{ offline: !apiOnline }"></span><span>{{ apiOnline ? 'NLP 服务已就绪' : 'NLP 服务离线' }}</span></div>
        <div class="sidebar-foot">Vue 3 · FastAPI · SQLAlchemy</div>
      </div>
    </aside>

    <main class="main-area">
      <header class="topbar">
        <div class="breadcrumb"><span>评论洞察</span><span class="crumb-divider">/</span><strong>{{ page === 'overview' ? '数据总览' : page === 'history' ? '任务记录' : '分析工作台' }}</strong></div>
        <div class="topbar-right"><span class="live-indicator"></span><span>本地演示环境</span><el-button circle text aria-label="刷新数据" title="刷新数据" @click="refreshData"><el-icon><Refresh /></el-icon></el-button></div>
      </header>

      <section v-if="page === 'overview'" class="page-content">
        <div class="page-heading">
          <div><p class="eyebrow">评论数据分析</p><h1>数据总览</h1><p class="heading-copy">从评论中提取观点，快速掌握用户体验。</p></div>
          <el-button type="primary" :icon="Lightning" @click="page = 'workspace'">开始分析</el-button>
        </div>

        <div class="stats-grid">
          <div v-for="stat in stats" :key="stat.label" class="stat-card">
            <div class="stat-top"><span>{{ stat.label }}</span><span class="stat-icon" :class="stat.tone"><el-icon><component :is="stat.icon" /></el-icon></span></div>
            <div class="stat-value">{{ stat.value }}<small>{{ stat.unit }}</small></div>
            <div class="stat-foot">累计记录</div>
          </div>
        </div>

        <div class="overview-grid">
          <section class="panel overview-analysis">
            <div class="panel-head"><div><h2>情感分布</h2><p>基于已保存的评论分析结果</p></div><span class="analysis-total">{{ dashboard.total_comments }} 条</span></div>
            <div class="sentiment-summary">
              <div class="sentiment-number">{{ positivePercent }}<small>%</small></div>
              <div><strong>正向评论占比</strong><p>帮助快速了解整体评价倾向</p></div>
            </div>
            <div class="distribution-list">
              <div class="distribution-row"><div><span class="legend-dot positive-dot"></span>正向</div><div class="progress-track"><i class="progress-positive" :style="{ width: (dashboard.total_comments ? dashboard.positive_count / dashboard.total_comments * 100 : 0) + '%' }"></i></div><strong>{{ dashboard.positive_count }}</strong></div>
              <div class="distribution-row"><div><span class="legend-dot negative-dot"></span>负向</div><div class="progress-track"><i class="progress-negative" :style="{ width: (dashboard.total_comments ? dashboard.negative_count / dashboard.total_comments * 100 : 0) + '%' }"></i></div><strong>{{ dashboard.negative_count }}</strong></div>
              <div class="distribution-row"><div><span class="legend-dot neutral-dot"></span>中性</div><div class="progress-track"><i class="progress-neutral" :style="{ width: (dashboard.total_comments ? dashboard.neutral_count / dashboard.total_comments * 100 : 0) + '%' }"></i></div><strong>{{ dashboard.neutral_count }}</strong></div>
            </div>
          </section>

          <section class="panel recent-panel">
            <div class="panel-head"><div><h2>最近任务</h2><p>最近保存的评论分析批次</p></div><button class="text-link" @click="page = 'history'">查看全部 <span>→</span></button></div>
            <div v-if="dashboard.recent_batches.length" class="recent-list">
              <button v-for="item in dashboard.recent_batches.slice(0, 4)" :key="item.id" class="recent-row" @click="openBatch(item)">
                <span class="recent-icon"><el-icon><Document /></el-icon></span>
                <span class="recent-main"><strong>{{ item.title }}</strong><small>{{ dateText(item.created_at) }}</small></span>
                <span class="recent-count">{{ item.total_count }} 条</span>
                <span class="row-chevron">›</span>
              </button>
            </div>
            <div v-else class="empty-state"><div class="empty-symbol"><el-icon><Search /></el-icon></div><strong>还没有分析记录</strong><p>运行第一批评论分析后，结果会出现在这里。</p></div>
          </section>
        </div>
        <div class="overview-footnote"><span class="footnote-line"></span><span>分析结果基于本地模型生成，建议结合原始评论进行复核。</span></div>
      </section>

      <section v-else-if="page === 'workspace'" class="page-content">
        <div class="page-heading workspace-heading">
          <div><p class="eyebrow">NLP 工具集</p><h1>分析工作台</h1><p class="heading-copy">选择分析方式，查看可解释的文本处理结果。</p></div>
        </div>

        <el-tabs v-model="activeTool" class="tool-tabs">
          <el-tab-pane name="batch">
            <template #label><span class="tab-label"><el-icon><Files /></el-icon>批量评论分析</span></template>
            <section class="tool-section">
              <div class="tool-intro"><div class="tool-index">01</div><div><h2>评论分析与报告</h2><p>逐行输入评论，生成情感标签、关键词及可追溯的分析报告。</p></div></div>
              <div class="form-grid">
                <label class="field-block"><span>任务名称</span><el-input v-model="batchTitle" maxlength="120" placeholder="例如：春季酒店服务评价" /></label>
                <label class="field-block"><span>评论文本 <small>每行一条，最多 100 条</small></span><el-input v-model="batchText" type="textarea" :rows="7" maxlength="10000" show-word-limit placeholder="输入评论，每行一条" /></label>
                <div class="form-actions"><span class="form-hint">文本会经过情感分类与关键词提取，并保存到分析任务记录。</span><el-button type="primary" :loading="loading" :icon="Lightning" @click="runBatch">运行分析</el-button></div>
              </div>
            </section>

            <section v-if="currentBatch" class="result-section">
              <div class="result-heading"><div><p class="eyebrow">任务 #{{ currentBatch.id }}</p><h2>{{ currentBatch.title }}</h2></div><el-button plain :loading="reportLoading" :icon="Document" @click="generateReport()">生成分析报告</el-button></div>
              <div class="result-counts"><span><b>{{ currentBatch.total_count }}</b> 条评论</span><span class="positive-text">正向 {{ currentBatch.positive_count }}</span><span class="negative-text">负向 {{ currentBatch.negative_count }}</span><span class="neutral-text">中性 {{ currentBatch.neutral_count }}</span></div>
              <el-table :data="currentBatch.items" class="results-table" stripe>
                <el-table-column prop="text" label="评论内容" min-width="280" show-overflow-tooltip />
                <el-table-column label="情感" width="100"><template #default="scope"><span class="sentiment-pill" :class="scope.row.label">{{ labelName(scope.row.label) }}</span></template></el-table-column>
                <el-table-column label="置信度" width="115"><template #default="scope">{{ Math.round(scope.row.score * 100) }}%</template></el-table-column>
                <el-table-column label="关键词" min-width="200"><template #default="scope"><span class="table-keywords">{{ scope.row.keywords.map((item) => item.word).join(' · ') || '—' }}</span></template></el-table-column>
              </el-table>
            </section>

            <section v-if="currentReport" class="report-preview">
              <div class="report-preview-head"><span class="report-symbol"><el-icon><Document /></el-icon></span><div><h3>分析报告已生成</h3><p>报告 #{{ currentReport.id }} · {{ dateText(currentReport.created_at) }}</p></div></div>
              <pre>{{ currentReport.content }}</pre>
            </section>
          </el-tab-pane>

          <el-tab-pane name="keywords">
            <template #label><span class="tab-label"><el-icon><Search /></el-icon>关键词提取</span></template>
            <section class="tool-section">
              <div class="tool-intro"><div class="tool-index amber-index">02</div><div><h2>关键词提取</h2><p>基于 jieba 分词和 TF-IDF 权重，从输入文本中提取代表性词语。</p></div></div>
              <div class="form-grid">
                <label class="field-block"><span>评论文本</span><el-input v-model="keywordText" type="textarea" :rows="6" maxlength="4000" show-word-limit placeholder="粘贴一段评论或评论集合" /></label>
                <div class="form-actions"><span class="form-hint">算法：jieba 分词 + TF-IDF 排序</span><el-button type="primary" :loading="keywordLoading" :icon="Search" @click="extractKeywords">提取关键词</el-button></div>
              </div>
              <div v-if="keywordResults.length" class="keyword-results">
                <div class="result-label"><h3>提取结果</h3><span>{{ keywordResults.length }} 个词项</span></div>
                <div class="keyword-list"><div v-for="(item, index) in keywordResults" :key="item.word" class="keyword-item"><span class="keyword-rank">{{ String(index + 1).padStart(2, '0') }}</span><strong>{{ item.word }}</strong><span class="keyword-meter"><i :style="{ width: (item.weight / keywordResults[0].weight * 100) + '%' }"></i></span><small>{{ item.weight.toFixed(3) }}</small></div></div>
              </div>
            </section>
          </el-tab-pane>

          <el-tab-pane name="sentiment">
            <template #label><span class="tab-label"><el-icon><ChatDotRound /></el-icon>情感分类</span></template>
            <section class="tool-section">
              <div class="tool-intro"><div class="tool-index green-index">03</div><div><h2>情感分类</h2><p>识别评论情感倾向，并显示模型置信度与测试集评价指标。</p></div></div>
              <div class="form-grid">
                <label class="field-block"><span>评论文本</span><el-input v-model="sentimentText" type="textarea" :rows="5" maxlength="2000" show-word-limit placeholder="输入一条评论" /></label>
                <div class="form-actions"><span class="form-hint">模型：字符级 TF-IDF + Logistic Regression</span><el-button type="primary" :loading="sentimentLoading" :icon="DataAnalysis" @click="classifySentiment">分析情感</el-button></div>
              </div>
              <div v-if="sentimentResult" class="sentiment-result" :class="sentimentResult.label">
                <div class="sentiment-result-mark"><el-icon><component :is="sentimentResult.label === 'positive' ? TrendCharts : sentimentResult.label === 'negative' ? Histogram : ChatDotRound" /></el-icon></div>
                <div class="sentiment-result-copy"><span>分类结果</span><strong>{{ labelName(sentimentResult.label) }}</strong></div>
                <div class="confidence-block"><span>模型置信度</span><strong>{{ Math.round(sentimentResult.score * 100) }}%</strong><div class="confidence-track"><i :style="{ width: (sentimentResult.score * 100) + '%' }"></i></div></div>
              </div>
              <div v-if="sentimentMetrics" class="evaluation-strip">
                <div><span>评估数据</span><strong>{{ sentimentMetrics.data_source }} · 80/20 留出集</strong></div>
                <div><span>Accuracy</span><strong>{{ Math.round(sentimentMetrics.accuracy * 100) }}%</strong></div>
                <div><span>Precision</span><strong>{{ Math.round(sentimentMetrics.precision * 100) }}%</strong></div>
                <div><span>Recall</span><strong>{{ Math.round(sentimentMetrics.recall * 100) }}%</strong></div>
                <div><span>F1</span><strong>{{ Math.round(sentimentMetrics.f1 * 100) }}%</strong></div>
              </div>
            </section>
          </el-tab-pane>
        </el-tabs>
      </section>

      <section v-else class="page-content">
        <div class="page-heading"><div><p class="eyebrow">持久化任务</p><h1>任务记录</h1><p class="heading-copy">查看已保存的分析批次，并重新打开结果。</p></div><el-button plain :icon="Refresh" @click="refreshData">刷新列表</el-button></div>
        <section class="history-panel">
          <div class="history-head"><div><strong>分析批次</strong><span>{{ batches.length }} 个任务</span></div><span class="history-columns">任务名称 / 评论数量 / 情感统计 / 创建时间</span></div>
          <button v-for="item in batches" :key="item.id" class="history-row" @click="openBatch(item)">
            <span class="history-batch-icon"><el-icon><Document /></el-icon></span>
            <span class="history-title"><strong>{{ item.title }}</strong><small>任务 #{{ item.id }}</small></span>
            <span class="history-total">{{ item.total_count }} 条评论</span>
            <span class="history-breakdown"><i class="positive-text">正 {{ item.positive_count }}</i><i class="negative-text">负 {{ item.negative_count }}</i><i class="neutral-text">中 {{ item.neutral_count }}</i></span>
            <span class="history-date">{{ dateText(item.created_at) }}</span><span class="row-chevron">›</span>
          </button>
          <div v-if="!batches.length" class="empty-state history-empty"><div class="empty-symbol"><el-icon><Files /></el-icon></div><strong>暂无任务</strong><p>完成一批评论分析后，记录会保存在这里。</p><el-button type="primary" @click="page = 'workspace'">前往分析工作台</el-button></div>
        </section>
      </section>
    </main>
  </div>
</template>
