<template>
  <div class="query-test-container">
    <p class="query-hint" v-if="!selectedDatabaseId">请选择一个知识库后再测试检索质量。</p>

    <div class="query-input-section">
      <textarea
        v-model="queryText"
        placeholder="输入一个研究问题，检查知识库会命中哪些片段..."
        rows="4"
        :disabled="!selectedDatabaseId || isQuerying"
        @keydown.ctrl.enter="handleQuery"
      ></textarea>
      <div class="query-actions">
        <span>Ctrl + Enter 快速查询</span>
        <button
          class="btn-query"
          @click="handleQuery"
          :disabled="!selectedDatabaseId || !queryText.trim() || isQuerying"
        >
          {{ isQuerying ? '查询中...' : '查询' }}
        </button>
      </div>
    </div>

    <div class="query-results" v-if="queryResults.length > 0 || queryError">
      <div v-if="queryError" class="error-message">
        {{ queryError }}
      </div>

      <div v-else class="results-list">
        <div
          v-for="(result, index) in queryResults"
          :key="index"
          class="result-item"
        >
          <div class="result-header">
            <span class="result-index">Hit {{ index + 1 }}</span>
            <span class="result-score">相似度 {{ formatScore(result.score) }}</span>
          </div>
          <div class="result-content">
            {{ result.content }}
          </div>
          <div class="result-meta" v-if="result.metadata">
            <div
              v-for="(value, key) in result.metadata"
              :key="key"
              class="meta-item"
            >
              <span class="meta-label">{{ key }}</span>
              <span class="meta-value">{{ value }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="empty-state" v-else-if="hasQueried && !isQuerying">
      <p>暂无查询结果</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { knowledgeApi } from '../api/knowledge'

const props = defineProps({
  selectedDatabaseId: {
    type: String,
    default: ''
  }
})

const queryText = ref('')
const isQuerying = ref(false)
const queryResults = ref([])
const queryError = ref('')
const hasQueried = ref(false)

const handleQuery = async () => {
  if (!props.selectedDatabaseId || !queryText.value.trim()) return

  isQuerying.value = true
  queryError.value = ''
  queryResults.value = []

  try {
    const response = await knowledgeApi.queryDatabase(
      props.selectedDatabaseId,
      queryText.value,
      {}
    )

    if (response.data.status === 'success') {
      queryResults.value = response.data.result || []
    } else {
      queryError.value = response.data.message || '查询失败'
    }
  } catch (error) {
    console.error('查询失败:', error)
    queryError.value = error.response?.data?.detail || error.message || '查询失败，请稍后重试'
  } finally {
    isQuerying.value = false
    hasQueried.value = true
  }
}

const formatScore = (score) => {
  if (typeof score === 'number') {
    return (score * 100).toFixed(2) + '%'
  }
  return score || 'N/A'
}

defineExpose({
  clearResults: () => {
    queryResults.value = []
    queryError.value = ''
    hasQueried.value = false
  }
})
</script>

<style scoped>
.query-test-container {
  background: #fff;
}

.query-hint {
  margin: 0 0 12px;
  padding: 10px 12px;
  border-radius: 7px;
  background: #fff7ed;
  color: #9a5a10;
  font-size: 13px;
}

.query-input-section {
  margin-bottom: 16px;
}

.query-input-section textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #cbd8e3;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  resize: vertical;
  box-sizing: border-box;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.query-input-section textarea:focus {
  outline: none;
  border-color: #1f8ed6;
  box-shadow: 0 0 0 3px rgba(31, 142, 214, 0.12);
}

.query-input-section textarea:disabled {
  background: #f8fbfd;
  cursor: not-allowed;
}

.query-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 10px;
}

.query-actions span {
  color: #7b8998;
  font-size: 12px;
}

.btn-query {
  min-width: 86px;
  min-height: 38px;
  background: #1f8ed6;
  color: white;
  border: none;
  border-radius: 7px;
  font-size: 14px;
  font-weight: 800;
  cursor: pointer;
}

.btn-query:hover:not(:disabled) {
  background: #1679b8;
}

.btn-query:disabled {
  background: #c7d3dd;
  cursor: not-allowed;
}

.query-results {
  max-height: 420px;
  overflow-y: auto;
}

.error-message {
  padding: 12px;
  background: #fff1f2;
  color: #be123c;
  border-radius: 7px;
  font-size: 14px;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-item {
  border: 1px solid #e0e8f0;
  border-radius: 8px;
  padding: 14px;
  background: #f8fbfd;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.result-index {
  font-size: 13px;
  font-weight: 800;
  color: #1f8ed6;
}

.result-score {
  font-size: 12px;
  color: #66778a;
}

.result-content {
  font-size: 13px;
  line-height: 1.6;
  color: #263445;
  margin-bottom: 12px;
  white-space: pre-wrap;
}

.result-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px solid #e0e8f0;
}

.meta-item {
  max-width: 100%;
  display: flex;
  gap: 5px;
  padding: 5px 8px;
  border-radius: 999px;
  background: #fff;
  font-size: 12px;
}

.meta-label {
  color: #66778a;
}

.meta-value {
  color: #263445;
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.empty-state {
  text-align: center;
  padding: 28px 16px;
  color: #66778a;
}
</style>
