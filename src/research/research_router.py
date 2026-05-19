from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from src.knowledge.knowledge import knowledge_base
from src.services.retrieval_tool import preview_knowledge_hits

from .research_models import (
    ResearchHistoryList,
    ResearchPreviewRequest,
    ResearchPreviewResponse,
)
from .research_store import delete_task, get_task, list_tasks


research_router = APIRouter(prefix="/api/research", tags=["research"])


@research_router.post("/preview")
async def preview_research(request: ResearchPreviewRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="query is required")

    if request.db_id:
        database = knowledge_base.get_database_info(request.db_id)
        if database is None:
            raise HTTPException(status_code=404, detail="knowledge base not found")
    hits = await preview_knowledge_hits(request.query, request.db_id, request.top_k)
    return ResearchPreviewResponse(
        query=request.query,
        db_id=request.db_id,
        hits=hits,
    ).model_dump()


@research_router.get("/history")
async def get_research_history():
    return ResearchHistoryList(tasks=list_tasks()).model_dump()


@research_router.get("/history/{task_id}")
async def get_research_history_detail(task_id: str):
    task = get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="research task not found")
    return task.model_dump()


@research_router.delete("/history/{task_id}")
async def delete_research_history(task_id: str):
    if not delete_task(task_id):
        raise HTTPException(status_code=404, detail="research task not found")
    return {"status": "deleted", "task_id": task_id}


@research_router.get("/history/{task_id}/report.md")
async def download_research_report(task_id: str):
    task = get_task(task_id, include_report=False)
    if task is None or not task.report_markdown_path:
        raise HTTPException(status_code=404, detail="research report not found")
    report_path = Path(task.report_markdown_path)
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="research report file not found")
    return FileResponse(
        report_path,
        media_type="text/markdown; charset=utf-8",
        filename=f"{task_id}.md",
    )
