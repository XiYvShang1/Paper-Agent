# Paper-Agent：多 Agent 学术研究操作系统

> 一个面向个人作品集展示的 Agent 工程项目。Paper-Agent 不只是“生成一篇论文综述”，而是把论文检索、论文阅读、研究分析、知识库检索、报告写作、引用溯源、历史记忆和成果导出串成一条可观察、可复用、可演示的多 Agent 工作流。

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Agent_API-009688.svg)](https://fastapi.tiangolo.com/)
[![Vue](https://img.shields.io/badge/Vue-3-42b883.svg)](https://vuejs.org/)

Paper-Agent 原本是一个自动化学术综述报告生成系统。本版本将它升级为一个 **Agent Lab**：重点展示 Agent 如何规划任务、调用工具、检索知识库、阅读论文、分析主题、组织写作、审阅内容、生成引用、沉淀历史，并最终导出研究成果。

## 项目定位

这个项目适合作为 **Agent 方向个人能力展示**：

- 它不是一个简单的 Chat 页面，而是一个完整的 Agent 产品原型。
- 它不是一次性生成文本，而是有任务状态、历史记录、引用溯源和成果导出。
- 它不是只有 prompt，而是包含后端 API、前端工作台、知识库、向量检索、SSE 流式反馈和本地持久化。
- 它能体现 Agent 工程中的关键能力：编排、工具调用、RAG、结构化输出、任务记忆、运行观测和结果交付。

## 截图与功能讲解

### 1. 研究控制台：从问题到最终报告

<img width="960" src="https://github.com/user-attachments/assets/b3617fee-ab47-4aac-9be7-0cb543fd706a" alt="Paper-Agent 研究控制台" />

主界面将最终报告放在中心区域，左侧则以 Agent Lab 的形式展示系统能力：Research、Agent Studio、Operations。报告不是模型黑盒输出，而是由一组 Agent 逐步协作生成。

这一页体现的 Agent 能力：

- **Search Agent** 将用户需求转成 arXiv 检索条件。
- **Reading Agent** 阅读论文并抽取结构化信息。
- **Analyse Agent** 进行聚类分析、深度分析和全局总结。
- **Writing Agent** 组织章节内容并生成报告正文。
- **Report Agent** 汇总章节，形成最终 Markdown 报告。
- 侧边栏直接展示 Flow、Memory、RAG、Graph、Trace、Pack、SSE 等 Agent 工程关键词。

### 2. 历史报告：Agent 任务记忆

<img width="960" src="https://github.com/user-attachments/assets/a27882fb-3bd8-4f44-b18f-8161bb0d44a6" alt="Paper-Agent 历史报告页面" />

历史报告页不再只依赖浏览器本地缓存，而是读取后端持久化任务记录。每次研究任务都会保存 query、状态、创建时间、论文数量、知识库命中、最终报告和下载入口。

这一页体现的 Agent 能力：

- Agent 任务可追踪，不是一次性对话。
- 生成结果可复用，可重新打开、下载或删除。
- 系统具备“任务记忆”，能支撑长流程研究场景。
- 历史记录为后续评估、复盘和二次生成提供基础。

### 3. 成果导出：从 Agent 输出到可交付资产

<img width="960" src="https://github.com/user-attachments/assets/18f2f0bc-6d2c-4b5f-a2b9-a87d16fcd6be" alt="Paper-Agent 成果导出页面" />

最终报告不是终点，而是可以继续打包、下载和复用的研究资产。系统支持报告复制、成果包导出、研究报告下载、技术分析下载和临时知识库下载。

这一页体现的 Agent 能力：

- Agent 输出被产品化为可交付成果。
- 报告、技术分析、知识库材料可以分开下载。
- 适合用于 Demo、答辩、项目展示和研究资料沉淀。
- 强调从“生成内容”到“交付工作流”的完整闭环。

## 核心 Agent 架构

```mermaid
flowchart LR
    A["用户研究需求"] --> B["Search Agent<br/>检索规划"]
    B --> C["Reading Agent<br/>论文阅读"]
    C --> D["Cluster Agent<br/>主题聚类"]
    D --> E["Deep Analysis Agent<br/>深度分析"]
    E --> F["Global Analysis Agent<br/>全局总结"]
    F --> G["Writing Director<br/>写作规划"]
    G --> H["Retrieval Agent<br/>知识检索"]
    K["Knowledge Base / ChromaDB<br/>用户知识库"] --> H
    H --> I["Writing Agent<br/>章节写作"]
    I --> J["Review Agent<br/>内容审阅"]
    J --> L["Report Agent<br/>报告整合"]
    L --> M["History Store<br/>任务记忆"]
    L --> N["Export Package<br/>成果导出"]
```

## Agent 分工说明

| Agent | 负责内容 | 展示价值 |
| --- | --- | --- |
| Search Agent | 将自然语言需求转成 arXiv 检索条件 | 体现任务规划和工具调用 |
| Reading Agent | 读取论文摘要与元信息，抽取结构化字段 | 体现信息抽取和结构化能力 |
| Cluster Agent | 对论文进行聚类和主题归纳 | 体现研究主题组织能力 |
| Deep Analysis Agent | 对每个主题进行深入分析 | 体现多阶段推理链路 |
| Global Analysis Agent | 形成全局研究判断 | 体现跨文献综合能力 |
| Retrieval Agent | 从临时论文库和用户知识库中召回资料 | 体现 RAG 能力 |
| Writing Agent | 根据大纲和检索材料生成章节 | 体现长文写作编排 |
| Review Agent | 审核章节质量并推动迭代 | 体现 Agent 自检闭环 |
| Report Agent | 汇总最终报告并追加引用来源 | 体现结果整合和可追溯输出 |

## 功能亮点

- **多 Agent 编排**：不是单模型问答，而是 Search、Reading、Analysis、Retrieval、Writing、Review、Report 多角色协作。
- **知识库增强生成**：支持选择知识库，在正式生成前预览 top-k 命中片段。
- **引用溯源**：报告中可以使用 `[KB-1]`、`[Paper-1]` 等引用编号，末尾生成参考来源。
- **任务历史持久化**：研究任务保存到本地 JSON，报告正文保存为 Markdown 文件。
- **成果导出中心**：支持从最新任务和历史任务导出报告与成果包。
- **Agent Studio 导航**：前端菜单刻意强调多 Agent 编排、检索实验室、引用溯源、运行观测等能力。
- **SSE 流式运行反馈**：后端任务进度可以实时推送到前端。
- **OpenAI-compatible 模型适配**：支持 DeepSeek、SiliconFlow、DashScope 等兼容接口。

## 为什么这更像 Agent 项目

普通论文总结工具通常是：

```text
用户输入问题 -> LLM 生成一段文本
```

Paper-Agent 的流程是：

```text
用户输入研究需求
-> Agent 规划检索条件
-> arXiv 工具检索论文
-> Agent 批量阅读论文
-> 向量库沉淀临时知识
-> Agent 聚类与深度分析
-> RAG 检索补充写作材料
-> Agent 分章节写作与审阅
-> 生成带引用来源的最终报告
-> 保存历史任务
-> 导出成果包
```

这条链路覆盖了 Agent 应用中非常关键的工程点：**规划、工具、记忆、检索、协作、审阅、追踪和交付**。

## 快速启动

后端：

```powershell
poetry install
copy .env.example .env
copy src\core\models.example.yaml src\core\models.yaml
poetry run python main.py
```

前端：

```powershell
cd web
npm install
npm run dev
```

默认地址：

- 前端：`http://localhost:5173`
- 后端：`http://localhost:8000`
- API 文档：`http://localhost:8000/docs`

## 模型配置

项目使用 OpenAI-compatible 接口。真实密钥只放在本地 `.env`，不要提交到 Git。

```env
DEEPSEEK_API_KEY=your_real_key
ARXIV_API_URL=http://export.arxiv.org/api/query
```

`src/core/models.yaml` 可以引用环境变量：

```yaml
default-model:
  model-provider: deepseek
  model: deepseek-v4-flash

deepseek:
  api_key: DEEPSEEK_API_KEY
  base_url: https://api.deepseek.com
  supports_response_format: false
```

如果看到下面的错误：

```text
Search failed: Error code: 401 - Authentication Fails, Your api key: ****_KEY is invalid
```

通常说明 `models.yaml` 仍然使用占位符，或者 `.env` 没有正确加载。确认 `.env` 位于项目根目录，变量名与 `models.yaml` 完全一致，并在修改后重启后端。

## 核心 API

- `POST /api/research`：启动研究任务，通过 SSE 返回进度。
- `POST /api/research/preview`：生成前预览知识库命中片段。
- `GET /api/research/history`：获取历史任务列表。
- `GET /api/research/history/{task_id}`：获取任务详情。
- `DELETE /api/research/history/{task_id}`：删除历史任务。
- `GET /api/research/history/{task_id}/report.md`：下载历史 Markdown 报告。
- `POST /api/export`：导出最新报告成果。

## 项目结构

```text
Paper-Agent/
├── main.py
├── src/
│   ├── agents/       # 多 Agent 工作流
│   ├── core/         # 配置、Prompt、模型客户端
│   ├── exports/      # 成果导出
│   ├── research/     # 历史记录、预览、引用 API
│   ├── services/     # 检索与知识库服务
│   └── tasks/        # arXiv 搜索
├── web/              # Vue 前端
├── docs/             # 设计文档
└── data/             # 本地运行数据，Git 忽略
```

## 安全说明

以下文件和目录只用于本地运行，不应提交：

- `.env`
- `src/core/models.yaml`
- `data/`
- `exports/`
- `logs/`
- `web/node_modules/`

仓库中只保留 `.env.example` 和 `src/core/models.example.yaml` 作为安全模板。

## 技术栈

- 后端：FastAPI、SSE、AutoGen、LangGraph、ChromaDB、PyMuPDF
- 前端：Vue 3、Vue Router、Vite
- 存储：本地 JSON 历史记录、Markdown 报告文件、ChromaDB 知识库
- 导出：Markdown、DOCX、PDF 成果包

## 致谢与许可

本项目基于 Paper-Agent 继续开发，遵循 MIT License。详情见 [LICENSE](LICENSE)。
