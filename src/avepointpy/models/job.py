"""Backup job models."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from mspcore import FromDictMixin

from .enums import JobStatus

__all__ = ["Job", "JobReportDetail"]

_FAILED = {JobStatus.FAILED, JobStatus.FAILED_TO_START}


@dataclass
class Job(FromDictMixin):
    """One backup (or scan) job for a customer.

    The API returns the count fields as strings; they are converted to ``int`` where
    possible. ``backup_size`` and ``job_duration`` are left as the API's display strings
    (format not documented).
    """

    job_id: str
    job_type: Optional[int] = None
    job_module: Optional[int] = None
    status: Optional[int] = None
    name: Optional[str] = None
    total_count: Optional[int] = None
    failed_count: Optional[int] = None
    successful_count: Optional[int] = None
    skipped_count: Optional[int] = None
    warning_count: Optional[int] = None
    backup_size: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    job_duration: Optional[str] = None
    last_modify_time: Optional[datetime] = None

    @property
    def is_failed(self) -> bool:
        return self.status in _FAILED

    @property
    def is_successful(self) -> bool:
        return self.status == JobStatus.FINISHED


@dataclass
class JobReportDetail(FromDictMixin):
    """One object row in a job report.

    ``status``: 0 success, 1 failed, 2 skipped, 3 filtered, 4 warning. ``finish_time`` is
    kept as a string because its format is not shown in the docs.
    """

    title: Optional[str] = None
    type: Optional[int] = None
    source_object_location: Optional[str] = None
    container: Optional[str] = None
    size: Optional[int] = None
    status: Optional[int] = None
    finish_time: Optional[str] = None
    comment: Optional[str] = None
    error_code: Optional[str] = None
