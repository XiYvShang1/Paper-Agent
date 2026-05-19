<template>
  <div class="file-upload-container">
    <div
      class="upload-zone"
      :class="{
        'drag-over': isDragOver,
        disabled: !selectedDatabaseId
      }"
      @dragover.prevent="handleDragOver"
      @dragleave.prevent="handleDragLeave"
      @drop.prevent="handleDrop"
      @click="triggerFileInput"
    >
      <div class="upload-mark">DOC</div>
      <p class="upload-text">
        {{ selectedDatabaseId ? '拖拽文件到此处或点击上传' : '请先选择知识库' }}
      </p>
      <p class="upload-hint" v-if="selectedDatabaseId">
        支持 {{ supportedTypes.join(', ') }}
      </p>
      <input
        ref="fileInput"
        type="file"
        multiple
        :accept="acceptTypes"
        @change="handleFileSelect"
        style="display: none"
      />
    </div>

    <div class="upload-progress" v-if="uploadQueue.length > 0">
      <div class="queue-header">
        <strong>上传队列</strong>
        <button class="btn-clear" @click="clearQueue" :disabled="isUploading">
          清空
        </button>
      </div>
      <div class="file-list">
        <div v-for="(file, index) in uploadQueue" :key="index" class="file-item">
          <div class="file-info">
            <span class="file-name">{{ file.name }}</span>
            <span class="file-size">{{ formatFileSize(file.size) }}</span>
          </div>
          <div class="file-status">
            <span class="status-badge" :class="file.status">
              {{ getStatusText(file.status) }}
            </span>
            <span v-if="file.status === 'uploading'" class="progress-text">
              {{ file.progress }}%
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { knowledgeApi } from '../api/knowledge'

const props = defineProps({
  selectedDatabaseId: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['upload-complete', 'upload-error'])

const fileInput = ref(null)
const isDragOver = ref(false)
const uploadQueue = ref([])
const isUploading = ref(false)
const supportedTypes = ref([])

const acceptTypes = computed(() => {
  return supportedTypes.value.map(type => `${type}`).join(',')
})

onMounted(async () => {
  await loadSupportedTypes()
})

const loadSupportedTypes = async () => {
  try {
    const response = await knowledgeApi.getSupportedTypes()
    supportedTypes.value = response.data.file_types || []
  } catch (error) {
    console.error('加载支持的文件类型失败', error)
    supportedTypes.value = ['pdf', 'docx', 'txt', 'md']
  }
}

const handleDragOver = () => {
  if (!props.selectedDatabaseId) return
  isDragOver.value = true
}

const handleDragLeave = () => {
  isDragOver.value = false
}

const handleDrop = (event) => {
  if (!props.selectedDatabaseId) return
  isDragOver.value = false
  addFilesToQueue(Array.from(event.dataTransfer.files))
}

const triggerFileInput = () => {
  if (!props.selectedDatabaseId) return
  fileInput.value.click()
}

const handleFileSelect = (event) => {
  addFilesToQueue(Array.from(event.target.files))
  event.target.value = ''
}

const addFilesToQueue = (files) => {
  files.forEach(file => {
    uploadQueue.value.push({
      file,
      name: file.name,
      size: file.size,
      status: 'pending',
      progress: 0,
      error: null
    })
  })
  processQueue()
}

const processQueue = async () => {
  if (isUploading.value) return
  isUploading.value = true

  for (let i = 0; i < uploadQueue.value.length; i++) {
    const item = uploadQueue.value[i]
    if (item.status === 'pending' || item.status === 'failed') {
      await uploadFile(item)
    }
  }

  isUploading.value = false
}

const uploadFile = async (item) => {
  item.status = 'uploading'
  item.progress = 0

  try {
    const response = await knowledgeApi.uploadFile(item.file, props.selectedDatabaseId)
    item.status = 'success'
    item.progress = 100

    const filePath = response.data.file_path
    await knowledgeApi.addDocuments(props.selectedDatabaseId, [filePath], { content_type: 'file' })
    emit('upload-complete', item)
  } catch (error) {
    item.status = 'failed'
    item.error = error.response?.data?.detail || error.message || '上传失败'
    emit('upload-error', item)
  }
}

const clearQueue = () => {
  uploadQueue.value = []
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

const getStatusText = (status) => {
  const statusMap = {
    pending: '等待',
    uploading: '上传中',
    success: '成功',
    failed: '失败'
  }
  return statusMap[status] || status
}

defineExpose({
  clearQueue
})
</script>

<style scoped>
.file-upload-container {
  margin-top: 0;
}

.upload-zone {
  border: 1px dashed #b8cadb;
  border-radius: 8px;
  padding: 28px 20px;
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s, box-shadow 0.2s;
  background: #f8fbfd;
}

.upload-zone:hover:not(.disabled),
.upload-zone.drag-over {
  border-color: #1f8ed6;
  background: #f0f8ff;
  box-shadow: inset 0 0 0 1px rgba(31, 142, 214, 0.16);
}

.upload-zone.disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.upload-mark {
  width: 58px;
  height: 58px;
  margin: 0 auto 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 7px;
  background: #e6f4fb;
  color: #1f8ed6;
  font-weight: 900;
}

.upload-text {
  margin: 0 0 8px;
  font-size: 15px;
  color: #263445;
  font-weight: 800;
}

.upload-hint {
  margin: 0;
  font-size: 12px;
  color: #66778a;
  line-height: 1.5;
}

.upload-progress {
  margin-top: 16px;
}

.queue-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.queue-header strong {
  color: #203348;
}

.file-list {
  max-height: 260px;
  overflow-y: auto;
  border: 1px solid #e0e8f0;
  border-radius: 8px;
  background: white;
}

.file-item {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 12px;
  border-bottom: 1px solid #edf2f7;
}

.file-item:last-child {
  border-bottom: none;
}

.file-info {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.file-name {
  color: #263445;
  font-size: 13px;
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-size {
  font-size: 12px;
  color: #66778a;
}

.file-status {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-badge {
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 800;
}

.status-badge.pending {
  background: #f1f5f9;
  color: #64748b;
}

.status-badge.uploading {
  background: #e6f4fb;
  color: #1f8ed6;
}

.status-badge.success {
  background: #e6fff2;
  color: #047857;
}

.status-badge.failed {
  background: #fff1f2;
  color: #be123c;
}

.progress-text {
  font-size: 12px;
  color: #1f8ed6;
  font-weight: 800;
}

.btn-clear {
  border: 1px solid #cbd8e3;
  background: #fff;
  color: #496174;
  border-radius: 7px;
  padding: 7px 12px;
  cursor: pointer;
}

.btn-clear:hover:not(:disabled) {
  border-color: #93aac0;
}

.btn-clear:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
