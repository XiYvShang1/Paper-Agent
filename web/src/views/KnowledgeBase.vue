<template>
  <div class="knowledge-page">
    <section class="agent-hero">
      <div class="hero-main">
        <p class="eyebrow">Agentic RAG Command Center</p>
        <h1>多 Agent 知识库编排台</h1>
        <p class="hero-copy">
          这里不是普通文件库，而是给 Search Agent、Retrieval Agent、Writing Agent、Review Agent
          提供长期记忆、证据检索和引用溯源的工作台。
        </p>
        <div class="hero-badges">
          <span>Memory Router</span>
          <span>Evidence Grounding</span>
          <span>Citation Trace</span>
          <span>Export Capsule</span>
        </div>
      </div>
      <div class="hero-orbit">
        <div class="orbit-core">Agent<br />Brain</div>
        <span class="orbit-dot search">Search</span>
        <span class="orbit-dot read">Read</span>
        <span class="orbit-dot retrieve">RAG</span>
        <span class="orbit-dot write">Write</span>
      </div>
      <div class="hero-actions">
        <button class="btn-primary" @click="showCreateModal = true">创建知识库</button>
        <button class="btn-secondary" @click="goBack">返回主页</button>
      </div>
    </section>

    <section class="agent-flow">
      <div class="flow-step">
        <span>01</span>
        <strong>Query Planner</strong>
        <p>把研究主题拆成检索意图和证据需求。</p>
      </div>
      <div class="flow-line"></div>
      <div class="flow-step">
        <span>02</span>
        <strong>Retrieval Agent</strong>
        <p>从选中知识库召回片段并打上来源编号。</p>
      </div>
      <div class="flow-line"></div>
      <div class="flow-step">
        <span>03</span>
        <strong>Writer + Reviewer</strong>
        <p>将证据写入报告，并生成参考来源清单。</p>
      </div>
    </section>

    <section class="capability-grid">
      <div class="capability-card accent-blue">
        <span class="capability-index">A01</span>
        <strong>生成前预检索</strong>
        <p>提交报告前先看知识库命中，展示 Agent 的可控性。</p>
      </div>
      <div class="capability-card accent-green">
        <span class="capability-index">A02</span>
        <strong>证据绑定写作</strong>
        <p>检索片段以 KB 编号进入写作上下文，减少纯生成感。</p>
      </div>
      <div class="capability-card accent-violet">
        <span class="capability-index">A03</span>
        <strong>引用链路可追踪</strong>
        <p>报告末尾自动追加参考来源，突出工程闭环。</p>
      </div>
      <div class="capability-card accent-amber">
        <span class="capability-index">A04</span>
        <strong>历史任务记忆</strong>
        <p>报告、检索结果和导出包被保存为 Agent 记忆资产。</p>
      </div>
    </section>

    <section class="stats-row">
      <div class="stat-card">
        <span>Knowledge Bases</span>
        <strong>{{ databases.length }}</strong>
        <p>可被 Agent 调用的记忆空间</p>
      </div>
      <div class="stat-card">
        <span>Documents</span>
        <strong>{{ totalDocuments }}</strong>
        <p>进入 RAG 上下文的资料资产</p>
      </div>
      <div class="stat-card selected">
        <span>Active Memory</span>
        <strong>{{ selectedDatabase?.name || '未选择' }}</strong>
        <p>本次报告生成的外部知识源</p>
      </div>
    </section>

    <div class="workspace-grid">
      <main class="library-panel">
        <div class="section-header">
          <div>
            <p class="eyebrow">Memory Assets</p>
            <h2>知识库列表</h2>
          </div>
          <span v-if="selectedDatabase" class="selected-pill">
            Active: {{ selectedDatabase.name }}
          </span>
        </div>

        <div class="loading-state" v-if="isLoading">
          <div class="spinner"></div>
          <p>正在加载知识库...</p>
        </div>

        <div class="empty-state" v-else-if="databases.length === 0">
          <h3>还没有 Agent 记忆库</h3>
          <p>创建一个知识库，让论文、网页、文档成为 Agent 写作时可检索、可引用的证据。</p>
          <button class="btn-primary" @click="showCreateModal = true">创建第一个知识库</button>
        </div>

        <div class="databases-grid" v-else>
          <DatabaseCard
            v-for="database in databases"
            :key="database.id"
            :database="database"
            :is-selected="selectedDatabaseId === database.id"
            @select="handleSelectDatabase"
            @delete="handleDeleteDatabase"
          />
        </div>
      </main>

      <aside class="tool-panel">
        <div class="agent-brief" :class="{ muted: !selectedDatabase }">
          <p class="eyebrow">Agent Context Brief</p>
          <h3>{{ selectedDatabase?.name || '等待选择知识库' }}</h3>
          <p>
            {{ selectedDatabase
              ? '该知识库将作为 Retrieval Agent 的当前工作记忆，参与预检索、写作引用和导出元数据。'
              : '选择左侧知识库后，上传、检索测试和报告上下文能力会立即激活。' }}
          </p>
          <div class="brief-checklist">
            <span :class="{ on: selectedDatabase }">Memory selected</span>
            <span :class="{ on: selectedDatabase }">RAG preview ready</span>
            <span :class="{ on: selectedDatabase }">Citation channel armed</span>
          </div>
        </div>

        <div class="agent-stack-card">
          <p class="eyebrow">Agent Stack</p>
          <div class="agent-row" v-for="agent in agentStack" :key="agent.name">
            <span>{{ agent.short }}</span>
            <div>
              <strong>{{ agent.name }}</strong>
              <p>{{ agent.desc }}</p>
            </div>
          </div>
        </div>

        <div class="panel-section">
          <div class="panel-heading">
            <span>Ingestion Agent</span>
            <strong>文件上传</strong>
          </div>
          <FileUpload
            :selected-database-id="selectedDatabaseId"
            @upload-complete="handleUploadComplete"
            @upload-error="handleUploadError"
          />
        </div>

        <div class="panel-section">
          <div class="panel-heading">
            <span>Retrieval Agent</span>
            <strong>查询测试</strong>
          </div>
          <QueryTest
            :selected-database-id="selectedDatabaseId"
            ref="queryTestRef"
          />
        </div>
      </aside>
    </div>

    <CreateDatabaseModal
      v-model:visible="showCreateModal"
      @submit="handleCreateDatabase"
    />

    <div class="toast" v-if="toast.show" :class="toast.type">
      {{ toast.message }}
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { knowledgeApi } from '../api/knowledge'
import DatabaseCard from '../components/DatabaseCard.vue'
import CreateDatabaseModal from '../components/CreateDatabaseModal.vue'
import FileUpload from '../components/FileUpload.vue'
import QueryTest from '../components/QueryTest.vue'

const router = useRouter()

const databases = ref([])
const selectedDatabaseId = ref('')
const selectedDatabase = ref(null)
const isLoading = ref(false)
const showCreateModal = ref(false)
const queryTestRef = ref(null)

const agentStack = [
  { short: 'S', name: 'Search Agent', desc: '规划检索条件并召回论文候选。' },
  { short: 'R', name: 'Reading Agent', desc: '抽取论文结构化研究事实。' },
  { short: 'K', name: 'Retrieval Agent', desc: '连接知识库证据与写作上下文。' },
  { short: 'W', name: 'Writing Agent', desc: '并行生成章节并保留来源编号。' },
  { short: 'V', name: 'Review Agent', desc: '检查内容质量与引用完整性。' }
]

const toast = ref({
  show: false,
  message: '',
  type: 'success'
})

const totalDocuments = computed(() => {
  return databases.value.reduce((sum, db) => sum + Number(db.document_count || 0), 0)
})

const normalizeDatabase = (db) => {
  if (!db) return null
  return {
    ...db,
    id: db.db_id || db.id
  }
}

onMounted(() => {
  loadDatabases()
})

const loadDatabases = async () => {
  isLoading.value = true
  try {
    const response = await knowledgeApi.getDatabases()
    const rawDatabases = response.data.databases || []
    databases.value = rawDatabases.map(db => normalizeDatabase(db)).filter(Boolean)
  } catch (error) {
    console.error('加载知识库列表失败', error)
    showToast('加载知识库列表失败', 'error')
  } finally {
    isLoading.value = false
  }
}

const handleSelectDatabase = async (database) => {
  if (selectedDatabaseId.value === database.id) {
    selectedDatabaseId.value = ''
    selectedDatabase.value = null
    showToast('已取消选择知识库')
    return
  }

  selectedDatabaseId.value = database.id
  selectedDatabase.value = database
  showToast(`已选择知识库：${database.name}`)

  if (queryTestRef.value) {
    queryTestRef.value.clearResults()
  }
}

const handleDeleteDatabase = async (database) => {
  if (!confirm(`确定要删除知识库"${database.name}"吗？此操作不可恢复。`)) {
    return
  }

  try {
    const dbIdToDelete = database.db_id || database.id
    await knowledgeApi.deleteDatabase(dbIdToDelete)

    if (selectedDatabaseId.value === database.id) {
      selectedDatabaseId.value = ''
      selectedDatabase.value = null
    }

    await loadDatabases()
    showToast('知识库删除成功')
  } catch (error) {
    console.error('删除知识库失败', error)
    showToast('删除知识库失败', 'error')
  }
}

const handleCreateDatabase = async (data) => {
  try {
    const response = await knowledgeApi.createDatabase(data)
    const newDb = response.data || response
    const normalizedDb = {
      ...newDb,
      id: newDb.db_id || newDb.id
    }
    await loadDatabases()
    showToast('知识库创建成功')
    return normalizedDb
  } catch (error) {
    console.error('创建知识库失败', error)
    showToast('创建知识库失败', 'error')
    throw error
  }
}

const handleUploadComplete = (file) => {
  showToast(`文件 "${file.name}" 上传成功`)
  loadDatabases()
}

const handleUploadError = (file) => {
  showToast(`文件 "${file.name}" 上传失败: ${file.error}`, 'error')
}

const showToast = (message, type = 'success') => {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 3000)
}

const goBack = () => {
  router.push('/')
}
</script>

<style scoped>
.knowledge-page {
  min-height: 100%;
  color: #263445;
}

.agent-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 260px auto;
  gap: 24px;
  align-items: center;
  padding: 30px;
  border: 1px solid #dbe6f2;
  border-radius: 8px;
  background:
    linear-gradient(135deg, rgba(24, 104, 167, 0.16), rgba(37, 177, 128, 0.1)),
    #ffffff;
  box-shadow: 0 16px 40px rgba(31, 47, 66, 0.08);
}

.eyebrow {
  margin: 0 0 8px;
  color: #2c7aa8;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0;
  text-transform: uppercase;
}

.agent-hero h1 {
  margin: 0;
  font-size: clamp(32px, 4vw, 48px);
  line-height: 1.08;
  color: #17283d;
}

.hero-copy {
  max-width: 820px;
  margin: 14px 0 0;
  color: #53677c;
  font-size: 16px;
  line-height: 1.75;
}

.hero-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 18px;
}

.hero-badges span,
.selected-pill,
.brief-checklist span {
  border-radius: 999px;
  font-size: 12px;
  font-weight: 800;
}

.hero-badges span {
  padding: 7px 10px;
  background: #eef7ff;
  border: 1px solid #cbe3f4;
  color: #176b9d;
}

.hero-orbit {
  position: relative;
  width: 230px;
  height: 160px;
  border: 1px solid #cfe0ee;
  border-radius: 8px;
  background: #f8fbfd;
  overflow: hidden;
}

.hero-orbit::before {
  content: '';
  position: absolute;
  inset: 28px;
  border: 1px dashed #9fc8e3;
  border-radius: 999px;
}

.orbit-core {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 82px;
  height: 82px;
  transform: translate(-50%, -50%);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  background: #17283d;
  color: #fff;
  text-align: center;
  font-weight: 900;
  line-height: 1.15;
}

.orbit-dot {
  position: absolute;
  padding: 5px 8px;
  border-radius: 999px;
  background: #fff;
  border: 1px solid #d7e4ef;
  color: #2c7aa8;
  font-size: 11px;
  font-weight: 900;
}

.orbit-dot.search { left: 14px; top: 18px; }
.orbit-dot.read { right: 18px; top: 28px; }
.orbit-dot.retrieve { left: 20px; bottom: 24px; }
.orbit-dot.write { right: 22px; bottom: 18px; }

.hero-actions,
.section-header,
.stats-row,
.agent-flow {
  display: flex;
  align-items: center;
  gap: 12px;
}

.hero-actions {
  flex-direction: column;
  align-items: stretch;
}

.btn-primary,
.btn-secondary {
  min-height: 42px;
  padding: 0 18px;
  border-radius: 7px;
  border: 1px solid transparent;
  cursor: pointer;
  font-size: 14px;
  font-weight: 800;
  transition: background 0.2s, border-color 0.2s, transform 0.2s;
}

.btn-primary {
  color: #fff;
  background: #1f8ed6;
}

.btn-primary:hover {
  background: #1679b8;
  transform: translateY(-1px);
}

.btn-secondary {
  color: #496174;
  background: #fff;
  border-color: #cbd8e3;
}

.agent-flow {
  margin: 18px 0;
  padding: 16px;
  background: #17283d;
  border-radius: 8px;
  color: #fff;
}

.flow-step {
  flex: 1;
}

.flow-step span {
  display: block;
  color: #66c7ff;
  font-weight: 900;
  margin-bottom: 6px;
}

.flow-step strong {
  display: block;
  margin-bottom: 5px;
}

.flow-step p {
  margin: 0;
  color: rgba(255, 255, 255, 0.74);
  line-height: 1.5;
}

.flow-line {
  width: 44px;
  height: 1px;
  background: rgba(255, 255, 255, 0.35);
}

.capability-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.capability-card,
.stat-card,
.library-panel,
.panel-section,
.agent-brief,
.agent-stack-card {
  background: #fff;
  border: 1px solid #e0e8f0;
  border-radius: 8px;
  box-shadow: 0 10px 28px rgba(30, 47, 66, 0.06);
}

.capability-card {
  padding: 16px;
  border-top-width: 4px;
}

.accent-blue { border-top-color: #1f8ed6; }
.accent-green { border-top-color: #1d9a74; }
.accent-violet { border-top-color: #7557d8; }
.accent-amber { border-top-color: #d9901f; }

.capability-index {
  display: block;
  margin-bottom: 10px;
  color: #1f8ed6;
  font-weight: 900;
}

.capability-card strong {
  display: block;
  margin-bottom: 7px;
  color: #263445;
}

.capability-card p {
  margin: 0;
  color: #657487;
  line-height: 1.55;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  flex: 1;
  padding: 16px;
}

.stat-card span {
  display: block;
  color: #66778a;
  font-size: 13px;
  margin-bottom: 8px;
}

.stat-card strong {
  display: block;
  color: #203348;
  font-size: 24px;
  line-height: 1.2;
}

.stat-card p {
  margin: 8px 0 0;
  color: #7b8998;
  font-size: 13px;
}

.stat-card.selected strong {
  font-size: 18px;
  color: #1f8ed6;
}

.workspace-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 430px;
  gap: 20px;
}

.library-panel {
  padding: 22px;
}

.section-header {
  justify-content: space-between;
  margin-bottom: 18px;
}

.section-header h2 {
  margin: 0;
  color: #203348;
  font-size: 24px;
}

.selected-pill {
  padding: 8px 12px;
  background: #e9f7ff;
  color: #1777b6;
}

.databases-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.tool-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.agent-brief,
.agent-stack-card,
.panel-section {
  padding: 20px;
}

.agent-brief h3 {
  margin: 0 0 10px;
  color: #203348;
}

.agent-brief p {
  margin: 0;
  color: #657487;
  line-height: 1.6;
}

.agent-brief.muted {
  background: #f8fbfd;
}

.brief-checklist {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
}

.brief-checklist span {
  padding: 7px 9px;
  background: #f1f5f9;
  color: #7b8998;
}

.brief-checklist span.on {
  background: #e6fff2;
  color: #047857;
}

.agent-row {
  display: grid;
  grid-template-columns: 34px minmax(0, 1fr);
  gap: 10px;
  padding: 12px 0;
  border-top: 1px solid #edf2f7;
}

.agent-row:first-of-type {
  border-top: none;
}

.agent-row > span {
  width: 34px;
  height: 34px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 7px;
  background: #17283d;
  color: #fff;
  font-weight: 900;
}

.agent-row strong {
  display: block;
  color: #203348;
  margin-bottom: 4px;
}

.agent-row p {
  margin: 0;
  color: #657487;
  font-size: 13px;
  line-height: 1.5;
}

.panel-heading {
  margin-bottom: 14px;
}

.panel-heading span {
  display: block;
  color: #2c7aa8;
  font-size: 12px;
  font-weight: 900;
  margin-bottom: 4px;
  text-transform: uppercase;
}

.panel-heading strong {
  color: #203348;
  font-size: 18px;
}

.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 56px 24px;
  border: 1px dashed #c7d6e4;
  border-radius: 8px;
  color: #657487;
  text-align: center;
}

.empty-state h3 {
  margin: 0 0 8px;
  color: #203348;
}

.empty-state p {
  max-width: 520px;
  margin: 0 0 18px;
  line-height: 1.6;
}

.spinner {
  width: 34px;
  height: 34px;
  border: 3px solid #e6edf3;
  border-top: 3px solid #1f8ed6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 14px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.toast {
  position: fixed;
  top: 20px;
  right: 20px;
  padding: 12px 18px;
  border-radius: 7px;
  color: white;
  font-size: 14px;
  font-weight: 800;
  z-index: 2000;
  background: #0f8f61;
}

.toast.error {
  background: #d33f49;
}

@media (max-width: 1320px) {
  .agent-hero {
    grid-template-columns: 1fr;
  }

  .hero-actions {
    flex-direction: row;
  }

  .hero-orbit {
    display: none;
  }

  .capability-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .workspace-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 820px) {
  .agent-flow,
  .stats-row {
    flex-direction: column;
    align-items: stretch;
  }

  .flow-line {
    display: none;
  }

  .capability-grid {
    grid-template-columns: 1fr;
  }

  .hero-actions {
    flex-wrap: wrap;
  }
}
</style>
