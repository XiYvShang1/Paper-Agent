from __future__ import annotations

import asyncio
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from .export_models import ExportRequest, LatestResearchResult
from .export_service import create_task_status, run_export_task
from .export_store import get_latest_result, get_task, save_task
from src.research.research_store import get_task as get_research_task


export_router = APIRouter(prefix="/api/exports", tags=["exports"])


@export_router.post("")
async def create_export(request: ExportRequest):
    latest_result = get_latest_result()
    if request.research_task_id:
        research_task = get_research_task(request.research_task_id)
        if research_task is None or not research_task.report_markdown:
            raise HTTPException(status_code=404, detail="research report not found")
        latest_result = LatestResearchResult(
            task_id=research_task.task_id,
            query=research_task.query,
            report_markdown=research_task.report_markdown,
            selected_db_id=research_task.selected_db_id,
            selected_db_name=research_task.selected_db_name,
            technical_analysis=research_task.technical_analysis,
            search_results=research_task.search_results,
            extracted_data=research_task.extracted_data,
            retrieval_hits=[hit.model_dump() for hit in research_task.retrieval_hits],
            citations=research_task.citations,
            created_at=research_task.created_at,
        )
    if latest_result is None or not latest_result.report_markdown:
        raise HTTPException(status_code=400, detail="当前没有可导出的最终报告")

    task = create_task_status(latest_result.query)
    save_task(task)
    asyncio.create_task(run_export_task(task, latest_result, request))
    return task.model_dump()


@export_router.get("/{task_id}")
async def get_export_status(task_id: str):
    task = get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="导出任务不存在")
    return task.model_dump()


@export_router.get("/{task_id}/download")
async def download_export_zip(task_id: str):
    task = get_task(task_id)
    if task is None or not task.zip_path:
        raise HTTPException(status_code=404, detail="成果包未生成")
    zip_path = Path(task.zip_path)
    if not zip_path.exists():
        raise HTTPException(status_code=404, detail="成果包文件不存在")
    return FileResponse(
        zip_path, media_type="application/zip", filename=f"{task_id}.zip"
    )


@export_router.get("/{task_id}/report.md")
async def download_report_markdown(task_id: str):
    task = get_task(task_id)
    if task is None or not task.export_dir:
        raise HTTPException(status_code=404, detail="导出任务不存在")
    markdown_path = Path(task.export_dir) / "研究报告.md"
    if not markdown_path.exists():
        raise HTTPException(status_code=404, detail="研究报告不存在")
    return FileResponse(
        markdown_path,
        media_type="text/markdown; charset=utf-8",
        filename="研究报告.md",
    )


@export_router.get("/{task_id}/metadata")
async def get_export_metadata(task_id: str):
    task = get_task(task_id)
    if task is None or not task.export_dir:
        raise HTTPException(status_code=404, detail="导出任务不存在")
    metadata_path = Path(task.export_dir) / "metadata.json"
    if not metadata_path.exists():
        raise HTTPException(status_code=404, detail="导出元数据不存在")
    return FileResponse(
        metadata_path,
        media_type="application/json",
        filename=f"{task_id}-metadata.json",
    )


@export_router.get("/{task_id}/technical-analysis.md")
async def download_technical_analysis_markdown(task_id: str):
    task = get_task(task_id)
    if task is None or not task.export_dir:
        raise HTTPException(status_code=404, detail="导出任务不存在")
    markdown_path = Path(task.export_dir) / "技术分析.md"
    if not markdown_path.exists():
        raise HTTPException(status_code=404, detail="技术分析不存在")
    return FileResponse(
        markdown_path,
        media_type="text/markdown; charset=utf-8",
        filename="技术分析.md",
    )


@export_router.get("/{task_id}/knowledge-base.json")
async def download_knowledge_base_json(task_id: str):
    task = get_task(task_id)
    if task is None or not task.export_dir:
        raise HTTPException(status_code=404, detail="导出任务不存在")
    json_path = Path(task.export_dir) / "知识库.json"
    if not json_path.exists():
        raise HTTPException(status_code=404, detail="知识库文件不存在")
    return FileResponse(
        json_path,
        media_type="application/json",
        filename="知识库.json",
    )
