from __future__ import annotations

import asyncio
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from uuid import uuid4

import aiohttp

from .export_models import (
    ExportRequest,
    ExportTaskStatus,
    LatestResearchResult,
    PaperDownloadResult,
)
from .export_store import save_task
from .pdf_renderer import render_markdown_to_pdf
from src.research.research_store import update_task as update_research_task


ROOT_DIR = Path(__file__).resolve().parents[2]
EXPORTS_DIR = ROOT_DIR / "exports"
TASKS_DIR = EXPORTS_DIR / "tasks"


def _slugify(text: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9\-\s]", "", text or "paper")
    safe = re.sub(r"\s+", "-", safe).strip("-")
    return (safe or "paper")[:80]


def _build_task_paths(task_id: str) -> Dict[str, Path]:
    task_dir = TASKS_DIR / task_id
    papers_dir = task_dir / "papers"
    return {
        "task_dir": task_dir,
        "papers_dir": papers_dir,
        "report_md": task_dir / "研究报告.md",
        "report_pdf": task_dir / "report.pdf",
        "technical_analysis_md": task_dir / "技术分析.md",
        "technical_analysis_pdf": task_dir / "technical_analysis.pdf",
        "technical_analysis_json": task_dir / "technical_analysis.json",
        "knowledge_base_json": task_dir / "知识库.json",
        "metadata": task_dir / "metadata.json",
        "zip": task_dir / "package.zip",
    }


def _extract_technical_analysis(technical_analysis: str | None) -> tuple[str, Dict]:
    if not technical_analysis:
        return "", {}
    try:
        parsed = json.loads(technical_analysis)
        if isinstance(parsed, dict):
            return str(parsed.get("global_analyse") or ""), parsed
    except Exception:
        pass
    return technical_analysis, {"raw": technical_analysis}


def _build_knowledge_base_payload(
    search_results: List[Dict], extracted_data: List[Dict]
) -> Dict:
    paper_lookup = {str(p.get("paper_id")): p for p in search_results}
    papers = []
    for index, paper in enumerate(extracted_data, start=1):
        paper_id = str(paper.get("paper_id") or f"paper-{index}")
        metadata = paper_lookup.get(paper_id, {})
        papers.append(
            {
                "paper_id": paper_id,
                "title": metadata.get("title") or paper_id,
                "pdf_url": metadata.get("pdf_url"),
                "authors": metadata.get("authors", []),
                "data": paper,
            }
        )
    return {"paper_count": len(papers), "papers": papers}


async def _download_paper(
    session: aiohttp.ClientSession, paper: Dict, index: int, papers_dir: Path
) -> PaperDownloadResult:
    paper_id = str(paper.get("paper_id") or f"paper-{index}")
    title = str(paper.get("title") or paper_id)
    pdf_url = paper.get("pdf_url")
    if not pdf_url:
        return PaperDownloadResult(
            paper_id=paper_id, title=title, status="skipped", reason="missing_pdf_url"
        )

    file_name = f"{index:02d}_{paper_id}_{_slugify(title)}.pdf"
    file_path = papers_dir / file_name
    try:
        async with session.get(
            pdf_url, timeout=aiohttp.ClientTimeout(total=30)
        ) as response:
            if response.status != 200:
                return PaperDownloadResult(
                    paper_id=paper_id,
                    title=title,
                    pdf_url=pdf_url,
                    status="failed",
                    reason=f"http_{response.status}",
                )
            content = await response.read()
            file_path.write_bytes(content)
            return PaperDownloadResult(
                paper_id=paper_id,
                title=title,
                pdf_url=pdf_url,
                status="downloaded",
                file_name=file_name,
            )
    except Exception as exc:
        return PaperDownloadResult(
            paper_id=paper_id,
            title=title,
            pdf_url=pdf_url,
            status="failed",
            reason=str(exc),
        )


async def _download_papers(
    search_results: List[Dict], limit: int, papers_dir: Path
) -> List[PaperDownloadResult]:
    papers_dir.mkdir(parents=True, exist_ok=True)
    selected = search_results[:limit]
    connector = aiohttp.TCPConnector(limit=3)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [
            _download_paper(session, paper, index + 1, papers_dir)
            for index, paper in enumerate(selected)
        ]
        return await asyncio.gather(*tasks)


def _write_zip(
    paths: Dict[str, Path], paper_results: List[PaperDownloadResult]
) -> None:
    with zipfile.ZipFile(paths["zip"], "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(paths["report_md"], arcname="研究报告.md")
        if paths["report_pdf"].exists():
            archive.write(paths["report_pdf"], arcname="report.pdf")
        if paths["technical_analysis_md"].exists():
            archive.write(paths["technical_analysis_md"], arcname="技术分析.md")
        if paths["technical_analysis_pdf"].exists():
            archive.write(
                paths["technical_analysis_pdf"], arcname="technical_analysis.pdf"
            )
        if paths["technical_analysis_json"].exists():
            archive.write(
                paths["technical_analysis_json"], arcname="technical_analysis.json"
            )
        if paths["knowledge_base_json"].exists():
            archive.write(paths["knowledge_base_json"], arcname="知识库.json")
        archive.write(paths["metadata"], arcname="metadata.json")
        for result in paper_results:
            if result.file_name:
                archive.write(
                    paths["papers_dir"] / result.file_name,
                    arcname=f"papers/{result.file_name}",
                )


async def run_export_task(
    task: ExportTaskStatus, latest_result: LatestResearchResult, request: ExportRequest
) -> None:
    paths = _build_task_paths(task.task_id)
    for path in (paths["task_dir"], paths["papers_dir"]):
        path.mkdir(parents=True, exist_ok=True)

    try:
        task.status = "rendering_report_pdf"
        task.message = "正在生成报告文件"
        task.export_dir = str(paths["task_dir"])
        save_task(task)

        paths["report_md"].write_text(latest_result.report_markdown, encoding="utf-8")
        render_markdown_to_pdf(latest_result.report_markdown, paths["report_pdf"])

        technical_analysis_text, technical_analysis_payload = (
            _extract_technical_analysis(latest_result.technical_analysis)
        )
        if technical_analysis_text:
            paths["technical_analysis_md"].write_text(
                technical_analysis_text, encoding="utf-8"
            )
            render_markdown_to_pdf(
                technical_analysis_text, paths["technical_analysis_pdf"]
            )
        if technical_analysis_payload:
            paths["technical_analysis_json"].write_text(
                json.dumps(technical_analysis_payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

        knowledge_base_payload = _build_knowledge_base_payload(
            latest_result.search_results,
            latest_result.extracted_data,
        )
        paths["knowledge_base_json"].write_text(
            json.dumps(knowledge_base_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        paper_results: List[PaperDownloadResult] = []
        if request.include_papers:
            task.status = "downloading_papers"
            task.message = "正在下载论文 PDF"
            save_task(task)
            paper_results = await _download_papers(
                latest_result.search_results, request.paper_limit, paths["papers_dir"]
            )

        task.status = "packaging"
        task.message = "正在打包成果包"
        task.paper_results = paper_results
        save_task(task)

        metadata = {
            "task_id": task.task_id,
            "query": latest_result.query,
            "research_task_id": latest_result.task_id,
            "selected_db_id": latest_result.selected_db_id,
            "selected_db_name": latest_result.selected_db_name,
            "created_at": latest_result.created_at.isoformat(),
            "exported_at": datetime.utcnow().isoformat(),
            "paper_limit": request.paper_limit,
            "include_papers": request.include_papers,
            "has_technical_analysis": bool(technical_analysis_text),
            "citations": latest_result.citations,
            "retrieval_hits": latest_result.retrieval_hits,
            "paper_results": [result.model_dump() for result in paper_results],
        }
        paths["metadata"].write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        _write_zip(paths, paper_results)

        has_failed_papers = any(result.status == "failed" for result in paper_results)
        task.status = "partial_success" if has_failed_papers else "completed"
        task.message = "成果包已生成"
        task.zip_path = str(paths["zip"])
        task.download_url = f"/api/exports/{task.task_id}/download"
        task.report_markdown_url = f"/api/exports/{task.task_id}/report.md"
        if paths["technical_analysis_md"].exists():
            task.technical_analysis_markdown_url = (
                f"/api/exports/{task.task_id}/technical-analysis.md"
            )
        if paths["knowledge_base_json"].exists():
            task.knowledge_base_markdown_url = (
                f"/api/exports/{task.task_id}/knowledge-base.json"
            )
        task.metadata_url = f"/api/exports/{task.task_id}/metadata"
        save_task(task)
        if latest_result.task_id:
            update_research_task(
                latest_result.task_id,
                export_download_url=task.download_url,
            )
    except Exception as exc:
        task.status = "failed"
        task.message = "导出失败"
        task.error = str(exc)
        save_task(task)


def create_task_status(query: str) -> ExportTaskStatus:
    task_id = f"{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid4().hex[:6]}"
    return ExportTaskStatus(
        task_id=task_id,
        status="queued",
        message="导出任务已创建",
        query=query,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
