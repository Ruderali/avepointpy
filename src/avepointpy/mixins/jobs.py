"""Backup jobs and job reports (permission ``elements.jobs.read.all``)."""

from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional

from ..models import Job, JobReportDetail
from ._base import API_PREFIX, index_paginator, token_paginator


class JobMixin:
    """Read-only access to a customer's backup job history."""

    def iter_jobs(
        self,
        customer_id: str,
        *,
        job_type: Optional[int] = None,
        job_module: Optional[int] = None,
        page_size: int = 100,
        max_items: Optional[int] = None,
    ) -> Iterator[Job]:
        """Yield jobs for a customer (``POST .../avpt-products/jobs/batch``).

        Args:
            customer_id: Customer id from :meth:`iter_customers`.
            job_type: Optional :class:`~avepointpy.models.JobType` filter.
            job_module: Optional module code filter (e.g. 303 Exchange Online).
        """
        body: Dict[str, Any] = {}
        if job_type is not None:
            body["jobType"] = int(job_type)
        if job_module is not None:
            body["jobModule"] = int(job_module)
        pager = index_paginator(
            self,
            f"{API_PREFIX}/customers/{customer_id}/avpt-products/jobs/batch",
            method="POST",
            json=body,
            page_size=page_size,
            max_items=max_items,
        )
        for item in pager:
            yield Job.from_dict(item)

    def list_jobs(self, customer_id: str, **kwargs: Any) -> List[Job]:
        """All jobs for a customer as a list. See :meth:`iter_jobs`."""
        return list(self.iter_jobs(customer_id, **kwargs))

    def list_failed_jobs(self, customer_id: str, **kwargs: Any) -> List[Job]:
        """Jobs whose status is failed or failed-to-start."""
        return [job for job in self.iter_jobs(customer_id, **kwargs) if job.is_failed]

    def last_successful_job(self, customer_id: str, **kwargs: Any) -> Optional[Job]:
        """Most recent finished job by ``end_time``, or ``None``.

        Sorted client-side: the API's ordering is not documented.
        """
        done = [j for j in self.iter_jobs(customer_id, **kwargs) if j.is_successful]
        dated = [j for j in done if j.end_time is not None]
        if dated:
            return max(dated, key=lambda j: j.end_time)  # type: ignore[arg-type,return-value]
        return done[0] if done else None

    def iter_job_report(
        self,
        customer_id: str,
        job_id: str,
        *,
        page_size: int = 1000,
        max_items: Optional[int] = None,
    ) -> Iterator[JobReportDetail]:
        """Yield per-object rows of a Cloud Backup for M365 job report."""
        pager = token_paginator(
            self,
            f"{API_PREFIX}/customers/{customer_id}/jobs/{job_id}/report-details",
            page_size=page_size,
            max_items=max_items,
        )
        for item in pager:
            yield JobReportDetail.from_dict(item)
