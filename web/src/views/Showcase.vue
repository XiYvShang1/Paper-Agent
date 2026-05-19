<template>
  <div class="showcase-page">
    <section class="showcase-hero">
      <p class="eyebrow">{{ page.eyebrow }}</p>
      <h1>{{ page.title }}</h1>
      <p>{{ page.description }}</p>
    </section>

    <section class="showcase-grid">
      <div v-for="card in page.cards" :key="card.title" class="showcase-card">
        <span>{{ card.kicker }}</span>
        <strong>{{ card.title }}</strong>
        <p>{{ card.desc }}</p>
      </div>
    </section>

    <section class="pipeline-card">
      <div class="pipeline-step" v-for="step in page.pipeline" :key="step">
        {{ step }}
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const pages = {
  agents: {
    eyebrow: 'Agent Studio',
    title: '多 Agent 编排',
    description: '展示从任务规划、工具调用、并行写作到质量审查的 Agent 协作拓扑。',
    cards: [
      { kicker: 'Planner', title: '任务拆解', desc: '将研究需求拆成搜索、阅读、分析、写作子任务。' },
      { kicker: 'Graph', title: 'LangGraph 工作流', desc: '节点状态明确，失败可定位，流程可扩展。' },
      { kicker: 'Team', title: '多角色协作', desc: 'Search、Reading、Retrieval、Writer、Reviewer 分工明确。' }
    ],
    pipeline: ['User Goal', 'Planner', 'Search Agent', 'Reading Agent', 'Analysis Agent', 'Writer Team', 'Review Agent']
  },
  lab: {
    eyebrow: 'Retrieval Lab',
    title: '检索实验室',
    description: '用于展示查询改写、知识库召回、相似度命中和 RAG 上下文装配能力。',
    cards: [
      { kicker: 'Query', title: '查询改写', desc: '把自然语言研究问题改写为多角度检索条件。' },
      { kicker: 'RAG', title: '知识库召回', desc: '从用户知识库与临时论文库中检索证据片段。' },
      { kicker: 'Rank', title: '命中解释', desc: '展示来源、相似度和元数据，让结果可检查。' }
    ],
    pipeline: ['Question', 'Query Rewrite', 'Vector Search', 'Hit Preview', 'Context Pack']
  },
  citations: {
    eyebrow: 'Citation Trace',
    title: '引用溯源',
    description: '突出报告不是纯生成文本，而是由论文和知识库证据共同支撑。',
    cards: [
      { kicker: 'KB', title: '知识库编号', desc: '知识库片段以 KB 编号进入写作上下文。' },
      { kicker: 'Paper', title: '论文编号', desc: '检索论文进入 Paper 编号，便于报告引用。' },
      { kicker: 'Export', title: '来源清单', desc: '报告末尾自动追加参考来源。' }
    ],
    pipeline: ['Evidence Hit', 'Citation ID', 'Section Writing', 'Report Merge', 'Reference List']
  },
  exports: {
    eyebrow: 'Export Center',
    title: '成果导出中心',
    description: '展示报告、技术分析、知识库 JSON、论文 PDF 和元数据打包能力。',
    cards: [
      { kicker: 'MD', title: 'Markdown 报告', desc: '保留结构化标题和引用编号。' },
      { kicker: 'PDF', title: 'PDF 渲染', desc: '将报告和技术分析渲染为可交付文件。' },
      { kicker: 'ZIP', title: '成果包', desc: '一键打包报告、论文、知识库和元数据。' }
    ],
    pipeline: ['Final Report', 'Render PDF', 'Download Papers', 'Build Metadata', 'Package ZIP']
  },
  monitor: {
    eyebrow: 'Observability',
    title: '运行观测',
    description: '展示 Agent 长流程运行中的阶段状态、错误节点和流式输出能力。',
    cards: [
      { kicker: 'SSE', title: '流式状态', desc: '每个节点的思考、生成、完成状态实时推送。' },
      { kicker: 'Error', title: '错误定位', desc: '按节点记录失败原因，便于重试与调试。' },
      { kicker: 'History', title: '任务追踪', desc: '历史任务保存查询、结果和导出信息。' }
    ],
    pipeline: ['Start', 'Node Status', 'Streaming UI', 'Failure Capture', 'History Record']
  }
}

const page = computed(() => pages[route.params.section] || pages.agents)
</script>

<style scoped>
.showcase-page {
  color: #263445;
}

.showcase-hero {
  padding: 30px;
  border: 1px solid #dbe6f2;
  border-radius: 8px;
  background:
    linear-gradient(135deg, rgba(31, 142, 214, 0.14), rgba(117, 87, 216, 0.1)),
    #ffffff;
}

.eyebrow {
  margin: 0 0 8px;
  color: #2c7aa8;
  font-size: 12px;
  font-weight: 900;
  text-transform: uppercase;
}

.showcase-hero h1 {
  margin: 0;
  font-size: clamp(30px, 4vw, 46px);
  color: #17283d;
}

.showcase-hero p:last-child {
  max-width: 760px;
  color: #5f6f85;
  line-height: 1.7;
}

.showcase-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin: 18px 0;
}

.showcase-card,
.pipeline-card {
  background: #fff;
  border: 1px solid #e0e8f0;
  border-radius: 8px;
  box-shadow: 0 10px 28px rgba(30, 47, 66, 0.06);
}

.showcase-card {
  padding: 18px;
}

.showcase-card span {
  color: #1f8ed6;
  font-size: 12px;
  font-weight: 900;
}

.showcase-card strong {
  display: block;
  margin: 10px 0 8px;
  color: #203348;
  font-size: 18px;
}

.showcase-card p {
  margin: 0;
  color: #657487;
  line-height: 1.6;
}

.pipeline-card {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 18px;
}

.pipeline-step {
  padding: 10px 12px;
  border-radius: 999px;
  background: #edf6fc;
  color: #176b9d;
  font-weight: 800;
}

@media (max-width: 900px) {
  .showcase-grid {
    grid-template-columns: 1fr;
  }
}
</style>
