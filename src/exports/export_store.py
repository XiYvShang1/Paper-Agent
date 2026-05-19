from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from .export_models import ExportTaskStatus, LatestResearchResult


_latest_result: Optional[LatestResearchResult] = None
_tasks: Dict[str, ExportTaskStatus] = {}


def set_latest_result(result: LatestResearchResult) -> None:
    global _latest_result
    _latest_result = result


def get_latest_result() -> Optional[LatestResearchResult]:
    return _latest_result


def save_task(task: ExportTaskStatus) -> ExportTaskStatus:
    task.updated_at = datetime.utcnow()
    _tasks[task.task_id] = task
    return task


def get_task(task_id: str) -> Optional[ExportTaskStatus]:
    return _tasks.get(task_id)
