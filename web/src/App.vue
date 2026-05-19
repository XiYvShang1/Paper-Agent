<template>
  <div class="app-container">
    <section class="report-hero">
      <p class="eyebrow">Paper Agent Research Console</p>
      <h1>智能调研报告生成</h1>
      <p>
        从论文检索、知识库预览、引用溯源到历史复用，把长流程报告生成拆成可检查、可回看、可导出的研究工作流。
      </p>
    </section>

    <section class="capability-row">
      <div class="capability-item">
        <strong>知识库预检索</strong>
        <span>生成前先看命中片段</span>
      </div>
      <div class="capability-item">
        <strong>来源可追溯</strong>
        <span>报告附带参考来源</span>
      </div>
      <div class="capability-item">
        <strong>历史报告</strong>
        <span>结果自动保存可复用</span>
      </div>
    </section>
    <h1>智能调研报告生成</h1>
    
    <div class="input-section">
      <textarea 
        v-model="userInput" 
        placeholder="请输入您想调研的问题..."
        rows="5"
        class="input-textarea"
      ></textarea>  
      
      <div class="input-actions">
        <button 
          class="btn-submit"
          @click="submitRequest" 
          :disabled="isSubmitting"
        >
          {{ isSubmitting ? '处理中...' : '提交' }}
        </button>
        
        <div class="knowledge-selector">
          <button 
            class="btn-select-knowledge"
            @click="showSelectModal = true"
          >
            {{ selectedDatabase ? `📚 ${selectedDatabase.name}` : '选择知识库' }}
          </button>
        </div>
      </div>
    </div>

    <div class="preview-section" v-if="showPreview">
      <div class="preview-header">
        <h2>知识库命中预览</h2>
        <span>{{ previewHits.length }} 条命中</span>
      </div>
      <p v-if="previewMessage">{{ previewMessage }}</p>
      <div class="preview-hit" v-for="hit in previewHits" :key="hit.id">
        <div class="preview-hit-title">
          <strong>{{ hit.id }}</strong>
          <span>{{ hit.source }}</span>
          <span v-if="hit.similarity !== null && hit.similarity !== undefined">
            {{ Number(hit.similarity).toFixed(4) }}
          </span>
        </div>
        <p>{{ hit.content }}</p>
      </div>
      <div class="preview-actions">
        <button class="btn-submit" @click="confirmKnowledgePreview">确认并生成</button>
        <button class="btn-secondary" @click="cancelKnowledgePreview">取消</button>
      </div>
    </div>

    <div class="progress-section" v-if="steps.length > 0" id="steps-container">
      <div 
        v-for="(step, index) in steps" 
        :key="index" 
        class="step-card"
        :class="{ 'error': step.isError, 'processing': step.isProcessing, 'show': step.show }"
      >
        <div class="step-header">
          <div class="step-title">
            {{ step.title }}
            <!-- 加载动画：当 isProcessing 为 true 时显示旋转圈圈 -->
            <span class="loading-spinner" v-if="step.isProcessing">⟳</span>
          </div>
          <div class="step-time">{{ new Date(step.timestamp).toLocaleTimeString() }}</div>
        </div>
        
        <!-- 思考部分 - 可展开/收缩 -->
        <div class="thinking-section" v-if="step.thinking">
          <div class="thinking-header" @click="step.showThinking = !step.showThinking">
            <span class="thinking-title">思考过程</span>
            <span class="toggle-icon" :class="{ 'expanded': step.showThinking }">
              ▼
            </span>
          </div>
          <div class="thinking-content" v-show="step.showThinking">
            {{ step.thinking }}
          </div>
        </div>
        
        <!-- 响应内容部分 -->
        <div class="step-content markdown-body" v-if="step.content" v-html="parseMarkdown(step.content)"></div>
      </div>
    </div>

	<!-- 人工审核部分 -->
	<div class="review-panel" v-if="isReviewing">
		<h2>AI 人工审核面板</h2>

		<div>
			<p>⚠️ 系统正在等待人工审核输入...</p>
			<textarea
				v-model="userReviewInput"
				placeholder="请进行人工审核..."
				rows="4"
				class="input-box"
			></textarea>
			<button @click="submitReviewInput" class="btn">提交审核结果</button>
		</div>
	</div>

	<!-- 最终报告部分 -->
    <div class="report-section" v-if="reportContent">
      <h2>最终报告</h2>
      <textarea 
        readonly 
        v-model="reportContent" 
        rows="20"
      ></textarea>
      <button @click="copyReport">复制报告</button>
      <button @click="startExport" :disabled="isExporting">{{ isExporting ? '导出中...' : '导出成果包' }}</button>
      <button v-if="exportDownloadUrl" @click="downloadExportPackage">下载成果包</button>
      <button v-if="reportMarkdownUrl" @click="openDownload(reportMarkdownUrl)">下载研究报告</button>
      <button v-if="technicalAnalysisMarkdownUrl" @click="openDownload(technicalAnalysisMarkdownUrl)">下载技术分析</button>
      <button v-if="knowledgeBaseMarkdownUrl" @click="openDownload(knowledgeBaseMarkdownUrl)">下载临时知识库</button>
      <p v-if="exportStatusMessage">{{ exportStatusMessage }}</p>
    </div>
    
    <!-- 知识库选择模态框 -->
    <SelectKnowledgeModal
      v-model:visible="showSelectModal"
      :current-database-id="selectedDatabase?.id || ''"
      @select="handleSelectDatabase"
      @create-database="handleCreateDatabase"
    />
  </div>
</template>

<script setup>
import { ref, nextTick, onBeforeUnmount, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { marked } from 'marked'
import DOMPurify from 'dompurify'
import SelectKnowledgeModal from './components/SelectKnowledgeModal.vue'
import { knowledgeApi } from './api/knowledge'

const router = useRouter()
const route = useRoute()

const userInput = ref('')
const userReviewInput = ref('')
const isSubmitting = ref(false)
const steps = ref([])
const reportContent = ref('')
const isExporting = ref(false)
const exportTaskId = ref('')
const exportStatusMessage = ref('')
const exportDownloadUrl = ref('')
const reportMarkdownUrl = ref('')
const technicalAnalysisMarkdownUrl = ref('')
const knowledgeBaseMarkdownUrl = ref('')
let exportPollingTimer = null
const eventSource = ref(null)
const isReviewing = ref(false)
const showSelectModal = ref(false)
const selectedDatabase = ref(null)
const showPreview = ref(false)
const previewHits = ref([])
const previewMessage = ref('')
const pendingQuery = ref('')
const pendingDbId = ref('')
const currentResearchTaskId = ref('')
const skipPreviewOnce = ref(false)

const currentActiveStep = ref(null); // 使用 ref 确保响应式
const activeSubSteps = ref(new Map()); // 追踪writing步骤的活跃子块（key为section_id）

// Markdown解析方法，增加安全过滤
const parseMarkdown = (content) => {
  if (!content) return '';
  // 1. 先用 marked 将 Markdown 解析为 HTML
  const html = marked.parse(content);
  // 2. 用 DOMPurify 过滤危险 HTML 内容（防止 XSS）
  return DOMPurify.sanitize(html);
};


// === 提交人工审核输入 ===
const submitReviewInput = async () => {
  if (!userReviewInput.value.trim()) {
    alert("请输入审核意见！");
    return;
  }
  try {
    const res = await fetch("/send_input", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input: userReviewInput.value }),
    });
    console.log("提交审核输出:", res.status);
    if (res.status != 200) {
      alert( "提交失败");
      return;
    }
    currentActiveStep.value.content = userReviewInput.value + "\n";
    isReviewing.value = false;
  } catch (err) {
    console.error(err);
    alert("提交失败，请检查网络连接");
  }
  return;
};

// deepseek修改后
const submitRequest = async () => {
  if (!userInput.value.trim()) return

  const dbId = selectedDatabase.value ? selectedDatabase.value.id : ''
  if (dbId && !skipPreviewOnce.value) {
    try {
      previewMessage.value = '正在检索所选知识库...'
      previewHits.value = []
      showPreview.value = true
      const res = await fetch('/api/research/preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userInput.value, db_id: dbId, top_k: 5 })
      })
      if (!res.ok) throw new Error('知识库预览失败')
      const data = await res.json()
      previewHits.value = data.hits || []
      previewMessage.value = previewHits.value.length
        ? '以下片段会作为本次报告的外部参考。'
        : '所选知识库没有命中片段，仍可继续生成。'
      pendingQuery.value = userInput.value
      pendingDbId.value = dbId
    } catch (error) {
      console.error(error)
      previewMessage.value = '知识库预览失败，可取消后重试。'
    }
    return
  }
  skipPreviewOnce.value = false

  isSubmitting.value = true
  steps.value = []
  reportContent.value = ''
  currentResearchTaskId.value = ''
  exportTaskId.value = ''
  exportStatusMessage.value = ''
  exportDownloadUrl.value = ''
  reportMarkdownUrl.value = ''
  technicalAnalysisMarkdownUrl.value = ''
  knowledgeBaseMarkdownUrl.value = ''
  
  // 初始化SSE连接
  let apiUrl = `/api/research?query=${encodeURIComponent(userInput.value)}`
  if (dbId) {
    apiUrl += `&db_id=${encodeURIComponent(dbId)}`
  }
  eventSource.value = new EventSource(apiUrl)

  eventSource.value.onmessage = (event) => {
    try {
      const backData  = JSON.parse(event.data);
      console.log('Received data:', backData );
      handleBackendData(backData); // 统一处理后端数据
    } catch (error) {
      console.error('Error processing event:', error);
    }
  };
    
  eventSource.value.onerror = () => {
    addStep('错误', '连接服务器失败', true);
    finishProcessing();
  };


    // 统一处理后端数据
  const handleBackendData = (backData) => {
    const { step, state, data } = backData;
    if (data?.task_id) {
      currentResearchTaskId.value = data.task_id
    }
    const handlers = {
      initializing: () => handleInitializing(step, data),
      thinking: () => handleThinking(step, data),
      generating: () => handleGenerating(step, data),
      user_review: () => handleUserReview(step, data),
      completed: () => handleComplete(step, data),
      error: () => handleError(step, data),
      finished: () => handleFinish(),
      task_created: () => {}
    };
 
    if (handlers[state]) {
      handlers[state]();
    } else {
      console.warn('Unknown state:', state, 'in step:', step);
    }
  };

  // 处理「阶段正在处理」状态：新增步骤，标记为活跃状态
  const handleInitializing = (step, data) => {
    // 创建处理中步骤（带加载动画标识）
    const stepElement = {
      step,
      title: `${getStepName(step)}阶段正在初始化`,
      thinking: data?.thinking || '',
      content: data?.content || '',
      isProcessing: false, // 用于渲染加载动画（圈圈）
      isError: false,
      timestamp: new Date().toISOString(),
      show: false,
      showThinking: true, // 控制思考部分的展开状态
    };
    steps.value.push(stepElement);
    if (step.startsWith("section_writing")) {
      // writing步骤添加子块数组
      activeSubSteps.value.set(step, stepElement);
    }else{
      currentActiveStep.value = stepElement; // 记录当前活跃步骤，供后续更新
    }

    nextTick(() => {
      stepElement.show = true;
      autoScroll();
    });
  };

      // 处理「阶段正在处理」状态：新增步骤，标记为活跃状态
  const handleThinking = (step, data) => {
    if(step.startsWith("section_writing")){
      currentActiveStep.value = activeSubSteps.value.get(step)
    }
    if (!currentActiveStep.value || currentActiveStep.value.step !== step) {
      console.warn(`No active step found for completed step: ${step}`);
      return;
    }
    // 更新步骤内容
    currentActiveStep.value.isProcessing = true;
    currentActiveStep.value.title = `${getStepName(step)}思考中`;
    // 处理思考部分和内容部分
    if (data) {
      currentActiveStep.value.thinking += data;
    }
    autoScroll();
  };

      // 处理「阶段正在思考」状态：新增步骤，标记为活跃状态
  const handleGenerating = (step, data) => {
    if(step.startsWith("section_writing")){
      currentActiveStep.value = activeSubSteps.value.get(step)
    }
    if (!currentActiveStep.value || currentActiveStep.value.step !== step) {
      console.warn(`No active step found for completed step: ${step}`);
      return;
    }
    // 更新步骤内容
    currentActiveStep.value.isProcessing = true;
    currentActiveStep.value.title = `${getStepName(step)}生成中`;
    // 处理思考部分和内容部分
    if (data) {
      currentActiveStep.value.content += data;
    }
    autoScroll();
  };

        // 处理「人工审核」状态
  const handleUserReview = (step, data) => {
    if (!currentActiveStep.value || currentActiveStep.value.step !== step) {
      console.warn(`No active step found for completed step: ${step}`);
      return;
    }
    // 更新步骤内容
	userReviewInput.value = data
	isReviewing.value = true;
    autoScroll();
  };

  // 处理「阶段完成」状态：更新当前活跃步骤的内容
  const handleComplete = (step, data) => {
    if(step.startsWith("section_writing")){
      currentActiveStep.value = activeSubSteps.value.get(step)
    }
    if (!currentActiveStep.value || currentActiveStep.value.step !== step) {
      console.warn(`No active step found for completed step: ${step}`);
      return;
    }
    // 更新步骤内容（关闭加载动画，显示结果）
    currentActiveStep.value.isProcessing = false;
    currentActiveStep.value.title = `${getStepName(step)}处理完成`;
    if (data) {
      currentActiveStep.value.content += data;
      if (step === 'reporting') {
        reportContent.value = data;
      }
    }
    currentActiveStep.value = null; // 清除活跃状态，等待下一阶段
    autoScroll();
  };

  // 处理「阶段出错」状态：更新当前活跃步骤的内容（标记错误）
  const handleError = (step, data) => {
    if(step.startsWith("section_writing")){
      currentActiveStep.value = activeSubSteps.value.get(step)
    }
    if (!currentActiveStep.value || currentActiveStep.value.step !== step) {
      console.warn(`No active step found for error step: ${step}`);
      return;
    }
    // 更新步骤内容（关闭加载动画，显示错误信息）
    currentActiveStep.value.isProcessing = false;
    currentActiveStep.value.isError = true;
    currentActiveStep.value.title = `${getStepName(step)}处理异常`;
    
    // 处理错误信息
    if (data) {
      currentActiveStep.value.content += data;
    }
    
    currentActiveStep.value = null; // 清除活跃状态
    autoScroll();
  };

  // 处理「所有阶段完成」状态
  const handleFinish = () => {
    // 新增最终完成步骤
    const finishStep = {
      step: 'finish',
      title: '所有阶段处理完成',
      content: '流程已结束',
      thinking: '',
      isProcessing: false,
      isError: false,
      timestamp: new Date().toISOString(),
      show: false,
      showThinking: false
    };
    steps.value.push(finishStep);
    nextTick(() => {
      finishStep.show = true;
      autoScroll();
      finishProcessing(); // 关闭连接
    });
  };

  // 辅助函数：获取阶段中文名称
  const getStepName = (step) => {
    const stepNames = {
      searching: '搜索',
      reading: '阅读',
      analyzing: '分析',
      writing: '撰写',
      writing_director: '撰写指导',
      section_writing: '撰写小节',
      reporting: '报告',

      // 扩展其他阶段
    };
    if(step.startsWith("section_writing")){
      const stepParts = step.split("_");
      const partNum = stepParts[stepParts.length - 1]; // 用 length-1 取最后一个元素
      stepNames[step] = "撰写第" + partNum + "部分";
    }
    return stepNames[step] || step;
  };

  // 结束流程
  const finishProcessing = () => {
    isSubmitting.value = false;
    eventSource.value?.close();
    activeSubSteps.value.clear(); // 清理活跃子块Map
  };

  // 自动滚动到最新步骤
  const autoScroll = () => {
    // 实现滚动逻辑（例如滚动到容器底部）
    const container = document.getElementById('steps-container');
    if (container) {
      container.scrollTop = container.scrollHeight;
    }
  };
}

const confirmKnowledgePreview = () => {
  showPreview.value = false
  if (pendingQuery.value) {
    userInput.value = pendingQuery.value
  }
  skipPreviewOnce.value = true
  submitRequest()
}

const cancelKnowledgePreview = () => {
  showPreview.value = false
  previewHits.value = []
  previewMessage.value = ''
  pendingQuery.value = ''
  pendingDbId.value = ''
}

const copyReport = () => {
  if (!reportContent.value) return
  navigator.clipboard.writeText(reportContent.value)
}

const pollExportStatus = async () => {
  if (!exportTaskId.value) return
  try {
    const res = await fetch(`/api/exports/${exportTaskId.value}`)
    if (!res.ok) throw new Error('获取导出状态失败')
    const data = await res.json()
    exportStatusMessage.value = data.message || data.status
    if (data.download_url) {
      exportDownloadUrl.value = data.download_url
    }
    if (data.report_markdown_url) {
      reportMarkdownUrl.value = data.report_markdown_url
    }
    if (data.technical_analysis_markdown_url) {
      technicalAnalysisMarkdownUrl.value = data.technical_analysis_markdown_url
    }
    if (data.knowledge_base_markdown_url) {
      knowledgeBaseMarkdownUrl.value = data.knowledge_base_markdown_url
    }
    if (['completed', 'partial_success', 'failed'].includes(data.status)) {
      isExporting.value = false
      if (exportPollingTimer) {
        clearInterval(exportPollingTimer)
        exportPollingTimer = null
      }
    }
  } catch (error) {
    console.error(error)
    exportStatusMessage.value = '导出状态获取失败'
    isExporting.value = false
    if (exportPollingTimer) {
      clearInterval(exportPollingTimer)
      exportPollingTimer = null
    }
  }
}

const startExport = async () => {
  if (!reportContent.value || isExporting.value) return
  try {
    isExporting.value = true
    exportStatusMessage.value = '正在创建导出任务...'
    const res = await fetch('/api/exports', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        include_papers: true,
        paper_limit: 10,
        research_task_id: currentResearchTaskId.value || null
      })
    })
    if (!res.ok) throw new Error('创建导出任务失败')
    const data = await res.json()
    exportTaskId.value = data.task_id
    exportStatusMessage.value = data.message || '导出任务已创建'
    if (exportPollingTimer) clearInterval(exportPollingTimer)
    exportPollingTimer = setInterval(pollExportStatus, 2000)
    pollExportStatus()
  } catch (error) {
    console.error(error)
    exportStatusMessage.value = '导出失败'
    isExporting.value = false
  }
}

const downloadExportPackage = () => {
  if (!exportDownloadUrl.value) return
  window.open(exportDownloadUrl.value, '_blank')
}

const openDownload = (url) => {
  if (!url) return
  window.open(url, '_blank')
}

const loadHistoryReport = async (taskId) => {
  if (!taskId) return
  try {
    const res = await fetch(`/api/research/history/${taskId}`)
    if (!res.ok) throw new Error('加载历史报告失败')
    const data = await res.json()
    currentResearchTaskId.value = data.task_id
    userInput.value = data.query || ''
    reportContent.value = data.report_markdown || ''
    exportDownloadUrl.value = data.export_download_url || ''
    reportMarkdownUrl.value = `/api/research/history/${data.task_id}/report.md`
    exportStatusMessage.value = data.status === 'completed' ? '已加载历史报告' : data.status
  } catch (error) {
    console.error(error)
    alert('加载历史报告失败')
  }
}

const handleSelectDatabase = async (database) => {
  if (!database) {
    selectedDatabase.value = null
    try {
      await knowledgeApi.selectDatabase('')
      console.log('已取消选择知识库')
    } catch (error) {
      console.error('取消选择知识库失败:', error)
      alert('取消选择知识库失败，请重试')
    }
    return
  }

  try {
    await knowledgeApi.selectDatabase(database.id)
    selectedDatabase.value = database
    console.log(`已选择知识库: ${database.name} (ID: ${database.id})`)
  } catch (error) {
    console.error('选择知识库失败:', error)
    alert('选择知识库失败，请重试')
  }
}

const handleCreateDatabase = () => {
  router.push('/knowledge')
}

const goToKnowledgeBase = () => {
  router.push('/knowledge')
}

onBeforeUnmount(() => {
  if (eventSource.value) {
    eventSource.value.close()
  }
  if (exportPollingTimer) {
    clearInterval(exportPollingTimer)
  }
})

onMounted(() => {
  if (route.query.reportId) {
    loadHistoryReport(route.query.reportId)
  }
})
</script>

<style scoped>
.app-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  color: #333;
  width: 100%;
  box-sizing: border-box;
}

.app-container > h1 {
  display: none;
}

.report-hero {
  padding: 28px;
  margin-bottom: 16px;
  border: 1px solid #dbe6f2;
  border-radius: 8px;
  background:
    linear-gradient(135deg, rgba(31, 142, 214, 0.13), rgba(55, 171, 137, 0.08)),
    #ffffff;
}

.eyebrow {
  margin: 0 0 8px;
  color: #2c7aa8;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0;
  text-transform: uppercase;
}

.report-hero h1 {
  margin: 0;
  color: #203348;
  text-align: left;
  font-size: clamp(28px, 4vw, 42px);
  line-height: 1.12;
}

.report-hero p:last-child {
  max-width: 820px;
  margin: 12px 0 0;
  color: #5d6f82;
  line-height: 1.7;
}

.capability-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.capability-item {
  padding: 14px 16px;
  border: 1px solid #e0e8f0;
  border-radius: 8px;
  background: #fff;
  box-shadow: 0 8px 22px rgba(31, 47, 66, 0.05);
}

.capability-item strong,
.capability-item span {
  display: block;
}

.capability-item strong {
  color: #203348;
  margin-bottom: 6px;
}

.capability-item span {
  color: #66778a;
  font-size: 13px;
}

h1 {
  text-align: center;
  color: #2c3e50;
  margin-bottom: 30px;
  font-weight: 600;
  font-size: clamp(24px, 3vw, 32px);
}

.input-section {
  margin-bottom: 20px;
  background: #f8f9fa;
  padding: clamp(15px, 3vw, 25px);
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  max-width: 100%;
  width: 100%;
  box-sizing: border-box;
}

.input-textarea {
  width: 100%;
  padding: clamp(12px, 2vw, 18px);
  margin-bottom: clamp(10px, 2vw, 20px);
  border: 1px solid #e1e5e9;
  border-radius: 8px;
  font-size: clamp(14px, 1.5vw, 16px);
  line-height: 1.5;
  transition: border-color 0.3s, box-shadow 0.3s;
  resize: vertical;
  font-family: inherit;
  box-sizing: border-box;
  min-height: 120px;
  max-height: 300px;
}

.input-textarea:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.15);
}

.input-textarea::placeholder {
  color: #adb5bd;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: clamp(10px, 2vw, 20px);
  flex-wrap: wrap;
}

.btn-submit {
  padding: clamp(10px, 1.5vw, 14px) clamp(20px, 4vw, 30px);
  background: #3498db;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: clamp(14px, 1.5vw, 16px);
  font-weight: 500;
  transition: background 0.3s, transform 0.2s;
  flex-shrink: 0;
  min-width: fit-content;
}

.btn-submit:hover:not(:disabled) {
  background: #2980b9;
  transform: translateY(-1px);
}

.btn-submit:active:not(:disabled) {
  transform: translateY(0);
}

.btn-submit:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
  transform: none;
}

.knowledge-selector {
  display: flex;
  gap: clamp(8px, 1.5vw, 12px);
  align-items: center;
  flex-shrink: 0;
  flex-wrap: wrap;
}

.btn-select-knowledge {
  padding: clamp(8px, 1.2vw, 12px) clamp(16px, 3vw, 24px);
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: clamp(12px, 1.2vw, 14px);
  font-weight: 500;
  transition: all 0.2s;
  white-space: nowrap;
  min-width: fit-content;
}

.btn-select-knowledge {
  background: #e3f2fd;
  color: #3498db;
  border: 2px solid #3498db;
}

.btn-select-knowledge:hover {
  background: #3498db;
  color: white;
  transform: translateY(-1px);
}

.preview-section {
  margin: 0 auto 20px;
  max-width: 1000px;
  background: #fff;
  border: 1px solid #dbe7f3;
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.preview-header,
.preview-hit-title,
.preview-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.preview-header {
  justify-content: space-between;
}

.preview-header h2 {
  margin: 0;
  font-size: 18px;
}

.preview-hit {
  border-top: 1px solid #edf2f7;
  padding: 12px 0;
}

.preview-hit p {
  margin: 8px 0 0;
  color: #4a5568;
  line-height: 1.5;
  max-height: 120px;
  overflow: auto;
}

.btn-secondary {
  background: #edf2f7;
  color: #2d3748;
  border: none;
  border-radius: 8px;
  padding: 12px 24px;
  cursor: pointer;
}

@media (max-width: 1200px) {
  .input-section {
    padding: 18px;
  }
  
  .input-textarea {
    padding: 14px;
    font-size: 15px;
  }
}

@media (max-width: 992px) {
  .input-section {
    padding: 16px;
  }
  
  .input-textarea {
    padding: 13px;
    font-size: 15px;
    min-height: 100px;
  }
}

@media (max-width: 768px) {
  .app-container {
    padding: 15px;
    max-width: 100%;
  }

  .capability-row {
    grid-template-columns: 1fr;
  }
  
  .input-section {
    padding: 15px;
    border-radius: 8px;
  }
  
  .input-actions {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  
  .btn-submit {
    width: 100%;
    padding: 12px 20px;
    font-size: 15px;
  }
  
  .knowledge-selector {
    width: 100%;
    justify-content: center;
    gap: 10px;
  }
  
  .btn-select-knowledge {
    flex: 1;
    text-align: center;
    padding: 10px 16px;
    font-size: 13px;
  }
  
  .input-textarea {
    padding: 12px;
    font-size: 14px;
    min-height: 80px;
  }
  
  .progress-section,
  .report-section {
    max-width: 100%;
  }
}

@media (max-width: 480px) {
  .app-container {
    padding: 10px;
  }
  
  h1 {
    font-size: 24px;
    margin-bottom: 20px;
  }
  
  .input-section {
    padding: 12px;
  }
  
  .input-textarea {
    padding: 10px;
    font-size: 14px;
    min-height: 70px;
    max-height: 200px;
  }
  
  .btn-submit {
    padding: 10px 16px;
    font-size: 14px;
  }
  
  .btn-select-knowledge {
    padding: 8px 12px;
    font-size: 12px;
  }
}

@media (min-width: 1400px) {
  .app-container {
    max-width: 1000px;
  }
}

.progress-section {
  margin: 0 auto 20px;
  max-width: 1000px;
  max-height: 500px;
  overflow-y: auto;
  padding-right: 5px;
}

.step-card {
  transition: all 0.3s ease;
  opacity: 0;
  transform: translateY(20px);
  border-radius: 10px;
  padding: 0;
  margin-bottom: 20px;
  background: white;
  box-shadow: 0 3px 15px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.step-card.show {
  opacity: 1;
  transform: translateY(0);
}

.step-card.error {
  border-left: 5px solid #e74c3c;
}

.step-card.processing {
  border-left: 5px solid #3498db;
}

.step-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: #f8f9fa;
  border-bottom: 1px solid #e9ecef;
}

.step-title {
  font-weight: 600;
  font-size: 16px;
  color: #2c3e50;
  display: flex;
  align-items: center;
}

.loading-spinner {
  display: inline-block;
  margin-left: 8px;
  animation: spin 1s linear infinite;
  color: #3498db;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.step-time {
  font-size: 14px;
  color: #7f8c8d;
}

.thinking-section {
  border-bottom: 1px solid #e9ecef;
}

.thinking-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  cursor: pointer;
  background: #f1f8ff;
  transition: background 0.2s;
}

.thinking-header:hover {
  background: #e3f2fd;
}

.thinking-title {
  font-weight: 500;
  color: #3498db;
}

.toggle-icon {
  transition: transform 0.3s;
  color: #7f8c8d;
}

.toggle-icon.expanded {
  transform: rotate(180deg);
}

.thinking-content {
  padding: 15px 20px;
  background: #f8fafc;
  color: #4a5568;
  font-size: 14px;
  line-height: 1.5;
  white-space: pre-wrap;
  border-top: 1px solid #e2e8f0;
}

.step-content {
  padding: 20px;
  white-space: pre-wrap;
  line-height: 1.6;
  color: #2d3748;
}

.report-section {
  margin: 30px auto;
  max-width: 1000px;
  background: #f8f9fa;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.report-section h2 {
  margin-top: 0;
  color: #2c3e50;
  font-weight: 600;
}

.report-section textarea {
  width: 100%;
  padding: 15px;
  margin-bottom: 15px;
  border: 1px solid #e1e5e9;
  border-radius: 8px;
  font-size: 16px;
  resize: vertical;
}

.report-section button {
  background: #27ae60;
  color: white;
  border: none;
  padding: 12px 25px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 16px;
  font-weight: 500;
  transition: background 0.3s;
}

.report-section button:hover {
  background: #219653;
}

/* 滚动条样式 */
.progress-section::-webkit-scrollbar {
  width: 6px;
}

.progress-section::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 10px;
}

.progress-section::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 10px;
}

.progress-section::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 引入Markdown样式（可根据需要调整） */
.markdown-body {
  box-sizing: border-box;
  min-width: 200px;
  max-width: 980px;
  margin: 0 auto;
  padding: 16px;
  line-height: 1.5;
  word-break: break-word;
}

.markdown-body h1,
.markdown-body h2,
.markdown-body h3 {
  margin-top: 24px;
  margin-bottom: 16px;
  font-weight: 600;
  line-height: 1.25;
}

.markdown-body p {
  margin-top: 0;
  margin-bottom: 16px;
}

.markdown-body ul,
.markdown-body ol {
  padding-left: 2em;
  margin-top: 0;
  margin-bottom: 16px;
}

.markdown-body strong {
  font-weight: 600;
}

.markdown-body em {
  font-style: italic;
}

.markdown-body a {
  color: #0366d6;
  text-decoration: none;
}

.markdown-body a:hover {
  text-decoration: underline;
}

.markdown-body code {
  padding: 0.2em 0.4em;
  margin: 0;
  font-size: 85%;
  background-color: rgba(27, 31, 35, 0.05);
  border-radius: 3px;
}

.review-panel {
  max-width: 600px;
  margin: 60px auto;
  text-align: center;
  padding: 20px;
  border-radius: 12px;
  background: #f8f9fa;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
}
.btn {
  background-color: #409eff;
  color: white;
  padding: 10px 16px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  margin-top: 10px;
}
.btn:hover {
  background-color: #66b1ff;
}
.input-box {
  width: 100%;
  margin-top: 10px;
  padding: 10px;
  border-radius: 8px;
  border: 1px solid #ccc;
  resize: vertical;
}

</style>
