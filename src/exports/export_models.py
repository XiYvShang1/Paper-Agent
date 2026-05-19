from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ExportRequest(BaseModel):
    include_papers: bool = Field(default=True)
    paper_limit: int = Field(default=10, ge=0, le=50)
    research_task_id: Optional[str] = None


class PaperDownloadResult(BaseModel):
    paper_id: str
    title: str
    pdf_url: Optional[str] = None
    status: str
    file_name: Optional[str] = None
    reason: Optional[str] = None


class ExportTaskStatus(BaseModel):
    task_id: str
    status: str
    message: str
    query: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    export_dir: Optional[str] = None
    zip_path: Optional[str] = None
    download_url: Optional[str] = None
    report_markdown_url: Optional[str] = None
    technical_analysis_markdown_url: Optional[str] = None
    knowledge_base_markdown_url: Optional[str] = None
    metadata_url: Optional[str] = None
    paper_results: List[PaperDownloadResult] = Field(default_factory=list)
    error: Optional[str] = None


class LatestResearchResult(BaseModel):
    task_id: Optional[str] = None
    query: str
    report_markdown: str
    selected_db_id: Optional[str] = None
    selected_db_name: Optional[str] = None
    technical_analysis: Optional[str] = None
    search_results: List[Dict[str, Any]] = Field(default_factory=list)
    extracted_data: List[Dict[str, Any]] = Field(default_factory=list)
    retrieval_hits: List[Dict[str, Any]] = Field(default_factory=list)
    citations: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
