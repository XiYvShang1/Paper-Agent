# Paper-Agent: Multi-Agent Research OS

> A personal Agent engineering showcase for academic research automation. Paper-Agent turns paper search, reading, analysis, RAG retrieval, report writing, citation tracing, history persistence, and export packaging into one visible multi-agent workflow.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Agent_API-009688.svg)](https://fastapi.tiangolo.com/)
[![Vue](https://img.shields.io/badge/Vue-3-42b883.svg)](https://vuejs.org/)

**Language**: English | [中文](README_CN.md)

Paper-Agent started as an academic survey report generation system. This version extends it into an **Agent Lab**: the UI is designed to show how agents plan, retrieve, read, analyze, write, review, cite, persist, and export research artifacts.

## Screenshots & Walkthrough

### 1. Research Console: report generation with Agent workflow context

<img width="960" src="https://github.com/user-attachments/assets/b3617fee-ab47-4aac-9be7-0cb543fd706a" alt="Paper-Agent research console showing a generated report" />

The main workspace keeps the generated report in the center while the left navigation exposes the Agent architecture: **Research**, **Agent Studio**, and **Operations**. The report output is not treated as a black box; it is connected to an agent runtime, RAG capability, citation trace, and export flow.

What this screen demonstrates:

- A multi-agent research pipeline that ends in a structured Markdown report.
- A product-style Agent Lab shell instead of a plain demo page.
- Report reuse actions such as copying the report and exporting the final package.
- A sidebar that makes the system's agent capabilities visible: flow, memory, RAG, graph, lab, trace, pack, and SSE.

### 2. History Center: persistent research memory

<img width="960" src="https://github.com/user-attachments/assets/a27882fb-3bd8-4f44-b18f-8161bb0d44a6" alt="Paper-Agent history page with a completed research task" />

The History page reads from backend task history instead of only relying on browser storage. Each task records the query, status, creation time, paper count, knowledge-base hits, final report, and download entry.

What this screen demonstrates:

- Research tasks are persisted as reusable artifacts.
- Completed reports can be reopened, downloaded, or deleted.
- The workflow has a memory layer, which is important for long-running Agent applications.

### 3. Export Hub: package the research result

<img width="960" src="https://github.com/user-attachments/assets/18f2f0bc-6d2c-4b5f-a2b9-a87d16fcd6be" alt="Paper-Agent report export actions" />

The final report screen exposes multiple delivery actions. Beyond the visible Markdown report, the system can package report content, technical analysis, and temporary knowledge-base material into reusable outputs.

What this screen demonstrates:

- A report is not the endpoint; it becomes an exportable research asset.
- The export flow supports presentation, review, and handoff scenarios.
- The UI emphasizes Agent deliverables: generated report, technical analysis, and knowledge artifacts.

## Why It Matters

Most paper-summary demos stop at "ask a model and render text." Paper-Agent is built around a stronger Agent story:

- **Planning and search**: the Search Agent converts a user request into structured arXiv search conditions.
- **Reading and extraction**: the Reading Agent extracts core problem, methodology, datasets, metrics, results, limitations, and contributions.
- **Analysis**: cluster, deep-analysis, and global-analysis agents turn paper-level notes into research-level conclusions.
- **RAG writing**: the writing stage can retrieve from the temporary paper knowledge base and selected user knowledge bases.
- **Review loop**: writing output can be checked before becoming part of the final report.
- **Citation tracing**: knowledge-base snippets and paper sources are converted into traceable citation entries.
- **Operational memory**: generated tasks are saved and can be revisited later.

## Agent Workflow

```mermaid
flowchart LR
    A["User research request"] --> B["Search Agent"]
    B --> C["Reading Agent"]
    C --> D["Cluster Agent"]
    D --> E["Deep Analysis Agent"]
    E --> F["Global Analysis Agent"]
    F --> G["Writing Director"]
    G --> H["Retrieval Agent"]
    K["Knowledge Base / ChromaDB"] --> H
    H --> I["Writing Agent"]
    I --> J["Review Agent"]
    J --> L["Report Agent"]
    L --> M["History Store"]
    L --> N["Export Package"]
```

## Feature Highlights

- **Multi-Agent orchestration**: Search, Reading, Analysis, Retrieval, Writing, Review, and Report agents cooperate in a full research workflow.
- **Knowledge-base preview**: when a knowledge base is selected, the system can preview top-k RAG hits before generation starts.
- **Citation provenance**: generated reports can use `[KB-1]` and `[Paper-1]` style references, with a source list appended to the final report.
- **Task history**: research tasks are persisted locally and exposed through backend APIs.
- **Export center**: reports and related artifacts can be exported from both the latest run and historical tasks.
- **Agent Studio UI**: the navigation and showcase pages are designed to make Agent capabilities obvious during demos.
- **SSE runtime feedback**: long-running research tasks stream progress to the frontend.

## Tech Stack

- Backend: FastAPI, SSE, AutoGen, LangGraph, ChromaDB, PyMuPDF
- Frontend: Vue 3, Vue Router, Vite
- Storage: local JSON history, Markdown report files, ChromaDB knowledge base
- Export: Markdown, DOCX, PDF-ready report packaging

## Quick Start

Backend:

```powershell
poetry install
copy .env.example .env
copy src\core\models.example.yaml src\core\models.yaml
poetry run python main.py
```

Frontend:

```powershell
cd web
npm install
npm run dev
```

Default URLs:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

## Model Configuration

The project uses OpenAI-compatible model APIs. Put real keys in the local `.env` file and keep them out of Git.

```env
DEEPSEEK_API_KEY=your_real_key
ARXIV_API_URL=http://export.arxiv.org/api/query
```

`src/core/models.yaml` can reference the environment variable:

```yaml
default-model:
  model-provider: deepseek
  model: deepseek-v4-flash

deepseek:
  api_key: DEEPSEEK_API_KEY
  base_url: https://api.deepseek.com
  supports_response_format: false
```

If you see this error:

```text
Search failed: Error code: 401 - Authentication Fails, Your api key: ****_KEY is invalid
```

It usually means the value in `models.yaml` is still a placeholder and was not resolved from `.env`. Make sure `.env` exists in the project root, the variable name matches exactly, and the backend is restarted after changes.

## Core APIs

- `POST /api/research`: start a research task and stream progress through SSE.
- `POST /api/research/preview`: preview top-k knowledge-base hits before generation.
- `GET /api/research/history`: list historical research tasks.
- `GET /api/research/history/{task_id}`: get one task's details.
- `DELETE /api/research/history/{task_id}`: delete a task.
- `GET /api/research/history/{task_id}/report.md`: download a historical Markdown report.
- `POST /api/export`: export the latest report artifacts.

## Project Structure

```text
Paper-Agent/
├── main.py
├── src/
│   ├── agents/       # Multi-agent workflow
│   ├── core/         # Config, prompts, model clients
│   ├── exports/      # Export models and stores
│   ├── research/     # History, preview, and citation APIs
│   ├── services/     # Retrieval and knowledge services
│   └── tasks/        # arXiv search
├── web/              # Vue frontend
├── docs/             # Design documents
└── data/             # Local runtime data, ignored by Git
```

## Security Notes

The following files and directories are local-only and should not be committed:

- `.env`
- `src/core/models.yaml`
- `data/`
- `exports/`
- `logs/`
- `web/node_modules/`

Use `.env.example` and `src/core/models.example.yaml` as safe templates.

## Attribution

This project is based on Paper-Agent and continues under the MIT License. See [LICENSE](LICENSE) for details.
