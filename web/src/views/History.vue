<template>
  <div class="history-container">
    <div class="page-header">
      <h1>历史报告</h1>
      <button class="btn-refresh" @click="loadHistory" :disabled="isLoading">
        {{ isLoading ? '刷新中...' : '刷新' }}
      </button>
    </div>

    <div class="loading-state" v-if="isLoading">正在加载历史报告...</div>

    <div class="empty-state" v-else-if="historyList.length === 0">
      <p>暂无历史报告</p>
      <button class="btn-create" @click="goToCreate">创建第一份报告</button>
    </div>

    <div class="history-list" v-else>
      <div v-for="item in historyList" :key="item.task_id" class="history-card">
        <div class="card-header">
          <div>
            <h3>{{ item.query || '未命名报告' }}</h3>
            <p>{{ formatDate(item.created_at) }}</p>
          </div>
          <span class="report-status" :class="item.status">
            {{ getStatusText(item.status) }}
          </span>
        </div>

        <div class="card-content">
          <p v-if="item.selected_db_name">知识库：{{ item.selected_db_name }}</p>
          <p v-if="item.error" class="error-text">{{ item.error }}</p>
          <p>论文：{{ item.search_results?.length || 0 }} 篇；知识库命中：{{ item.retrieval_hits?.length || 0 }} 条</p>
        </div>

        <div class="card-actions">
          <button class="btn-view" @click="viewReport(item)">查看详情</button>
          <button
            class="btn-view"
            v-if="item.report_markdown_path"
            @click="downloadReport(item)"
          >
            下载 Markdown
          </button>
          <button class="btn-delete" @click="deleteReport(item)">删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isLoading = ref(false)
const historyList = ref([])

const loadHistory = async () => {
  isLoading.value = true
  try {
    const res = await fetch('/api/research/history')
    if (!res.ok) throw new Error('加载历史报告失败')
    const data = await res.json()
    historyList.value = data.tasks || []
  } catch (error) {
    console.error(error)
    historyList.value = []
  } finally {
    isLoading.value = false
  }
}

const getStatusText = (status) => {
  const statusMap = {
    completed: '已完成',
    running: '处理中',
    failed: '失败',
    pending: '待处理'
  }
  return statusMap[status] || status || '未知'
}

const formatDate = (dateString) => {
  if (!dateString) return '未知时间'
  return new Date(dateString).toLocaleString('zh-CN')
}

const viewReport = (item) => {
  router.push({ path: '/', query: { reportId: item.task_id } })
}

const downloadReport = (item) => {
  window.open(`/api/research/history/${item.task_id}/report.md`, '_blank')
}

const deleteReport = async (item) => {
  if (!confirm(`确定删除报告"${item.query || item.task_id}"吗？`)) return
  try {
    const res = await fetch(`/api/research/history/${item.task_id}`, {
      method: 'DELETE'
    })
    if (!res.ok) throw new Error('删除失败')
    historyList.value = historyList.value.filter(
      record => record.task_id !== item.task_id
    )
  } catch (error) {
    console.error(error)
    alert('删除失败，请重试')
  }
}

const goToCreate = () => {
  router.push('/')
}

onMounted(loadHistory)
</script>

<style scoped>
.history-container {
  max-width: 1100px;
  margin: 0 auto;
  padding: 20px;
}

.page-header,
.card-header,
.card-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.page-header {
  margin-bottom: 24px;
  border-bottom: 1px solid #e2e8f0;
  padding-bottom: 16px;
}

.page-header h1 {
  margin: 0;
  color: #25364d;
}

.history-list {
  display: grid;
  gap: 16px;
}

.history-card {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 18px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
}

.history-card h3 {
  margin: 0 0 8px;
  color: #25364d;
}

.history-card p {
  margin: 0 0 8px;
  color: #5f6f85;
}

.report-status {
  padding: 6px 10px;
  border-radius: 999px;
  background: #edf2f7;
  color: #2d3748;
  white-space: nowrap;
}

.report-status.completed {
  background: #e6fff2;
  color: #047857;
}

.report-status.failed {
  background: #fff1f2;
  color: #be123c;
}

.btn-refresh,
.btn-create,
.btn-view,
.btn-delete {
  border: none;
  border-radius: 6px;
  padding: 9px 14px;
  cursor: pointer;
}

.btn-refresh,
.btn-create,
.btn-view {
  background: #3498db;
  color: #fff;
}

.btn-delete {
  background: #fee2e2;
  color: #b91c1c;
}

.empty-state,
.loading-state {
  text-align: center;
  padding: 48px 20px;
  color: #5f6f85;
}

.error-text {
  color: #b91c1c;
}

@media (max-width: 720px) {
  .page-header,
  .card-header,
  .card-actions {
    align-items: stretch;
    flex-direction: column;
  }
}
</style>
