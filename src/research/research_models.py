from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ResearchHit(BaseModel):
    id: str
    source_type: str
    source: str
    similarity: Optional[float] = None
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ResearchPreviewRequest(BaseModel):
    query: str
    db_id: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)


class ResearchPreviewResponse(BaseModel):
    query: str
    db_id: Optional[str] = None
    hits: List[ResearchHit] = Field(default_factory=list)


class ResearchTaskRecord(BaseModel):
    task_id: str
    query: str
    selected_db_id: Optional[str] = None
    selected_db_name: Optional[str] = None
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    report_markdown_path: Optional[str] = None
    report_markdown: Optional[str] = None
    technical_analysis: Optional[str] = None
    search_results: List[Dict[str, Any]] = Field(default_factory=list)
    extracted_data: List[Dict[str, Any]] = Field(default_factory=list)
    retrieval_hits: List[ResearchHit] = Field(default_factory=list)
    citations: List[Dict[str, Any]] = Field(default_factory=list)
    export_download_url: Optional[str] = None


class ResearchHistoryList(BaseModel):
    tasks: List[ResearchTaskRecord] = Field(default_factory=list)
