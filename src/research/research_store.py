from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.core.config import config

from .research_models import ResearchHit, ResearchTaskRecord


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(config.get("SAVE_DIR", ROOT_DIR / "data"))
if not DATA_DIR.is_absolute():
    DATA_DIR = ROOT_DIR / DATA_DIR
HISTORY_DIR = DATA_DIR / "research_history"
REPORTS_DIR = HISTORY_DIR / "reports"
HISTORY_PATH = HISTORY_DIR / "history.json"


def _ensure_dirs() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _read_records() -> List[ResearchTaskRecord]:
    _ensure_dirs()
    if not HISTORY_PATH.exists():
        return []
    try:
        raw = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return []
        return [ResearchTaskRecord.model_validate(item) for item in raw]
    except Exception:
        return []


def _write_records(records: List[ResearchTaskRecord]) -> None:
    _ensure_dirs()
    payload = [
        record.model_dump(mode="json", exclude={"report_markdown"})
        for record in records
    ]
    tmp_path = HISTORY_PATH.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(HISTORY_PATH)


def _report_path(task_id: str) -> Path:
    return REPORTS_DIR / f"{task_id}.md"


def _with_report(record: ResearchTaskRecord) -> ResearchTaskRecord:
    if record.report_markdown_path:
        path = Path(record.report_markdown_path)
        if path.exists():
            record.report_markdown = path.read_text(encoding="utf-8")
    return record


def create_task(
    *,
    query: str,
    selected_db_id: Optional[str] = None,
    selected_db_name: Optional[str] = None,
) -> ResearchTaskRecord:
    task_id = f"{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid4().hex[:6]}"
    record = ResearchTaskRecord(
        task_id=task_id,
        query=query,
        selected_db_id=selected_db_id,
        selected_db_name=selected_db_name,
        status="running",
    )
    records = _read_records()
    records.append(record)
    _write_records(records)
    return record


def upsert_task(record: ResearchTaskRecord) -> ResearchTaskRecord:
    records = _read_records()
    for index, existing in enumerate(records):
        if existing.task_id == record.task_id:
            record.updated_at = datetime.utcnow()
            records[index] = record
            _write_records(records)
            return record
    record.updated_at = datetime.utcnow()
    records.append(record)
    _write_records(records)
    return record


def update_task(task_id: str, **fields: Any) -> Optional[ResearchTaskRecord]:
    record = get_task(task_id, include_report=False)
    if record is None:
        return None
    for key, value in fields.items():
        setattr(record, key, value)
    record.updated_at = datetime.utcnow()
    upsert_task(record)
    return record


def complete_task(
    *,
    task_id: str,
    report_markdown: str,
    technical_analysis: Optional[str],
    search_results: List[Dict[str, Any]],
    extracted_data: List[Dict[str, Any]],
    retrieval_hits: List[ResearchHit],
    citations: List[Dict[str, Any]],
) -> Optional[ResearchTaskRecord]:
    path = _report_path(task_id)
    path.write_text(report_markdown, encoding="utf-8")
    return update_task(
        task_id,
        status="completed",
        completed_at=datetime.utcnow(),
        error=None,
        report_markdown_path=str(path),
        technical_analysis=technical_analysis,
        search_results=search_results,
        extracted_data=extracted_data,
        retrieval_hits=retrieval_hits,
        citations=citations,
    )


def fail_task(task_id: str, error: str) -> Optional[ResearchTaskRecord]:
    return update_task(task_id, status="failed", error=error)


def get_task(task_id: str, *, include_report: bool = True) -> Optional[ResearchTaskRecord]:
    for record in _read_records():
        if record.task_id == task_id:
            return _with_report(record) if include_report else record
    return None


def list_tasks() -> List[ResearchTaskRecord]:
    records = _read_records()
    return sorted(records, key=lambda item: item.created_at, reverse=True)


def delete_task(task_id: str) -> bool:
    records = _read_records()
    next_records = [record for record in records if record.task_id != task_id]
    if len(next_records) == len(records):
        return False
    report_path = _report_path(task_id)
    if report_path.exists():
        report_path.unlink()
    _write_records(next_records)
    return True
