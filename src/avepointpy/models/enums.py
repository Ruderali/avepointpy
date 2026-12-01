"""Integer codes used by the Elements API.

Model fields keep the raw ``int`` (unknown codes must not break parsing); use these enums
to compare or label them, e.g. ``JobStatus(job.status).name``.
"""

from __future__ import annotations

import enum

__all__ = ["CustomerJobStatus", "ManagementMode", "JobType", "JobStatus", "BackupModule"]


class CustomerJobStatus(enum.IntEnum):
    """Roll-up backup status on a customer record."""

    NA = 0
    WORKING = 1
    FAILED = 2
    WAITING_FOR_CONFIGURATION = 3
    MULTIPLE_ISSUES = 4
    FINISHED_WITH_EXCEPTION = 5
    NO_BACKUP_UPDATES = 6


class ManagementMode(enum.IntEnum):
    CUSTOMER_MANAGED = 0
    PARTNER_MANAGED = 1
    TO_BE_CONFIGURED = 2


class JobType(enum.IntEnum):
    """Service type filter for :meth:`JobMixin.list_jobs`."""

    M365_SCAN = 0
    M365 = 7
    GOOGLE_WORKSPACE_SCAN = 10
    GOOGLE_WORKSPACE = 11
    IAAS_PAAS = 12
    SALESFORCE = 15
    DYNAMICS_365 = 16


class JobStatus(enum.IntEnum):
    NONE = 0
    RUNNING = 1
    FINISHED = 2
    FAILED = 3
    FINISHED_WITH_EXCEPTION = 4
    SKIPPED = 5
    PENDING = 6
    FAILED_TO_START = 7
    CANCELED = 8
    REJECTED = 9
    STOPPED = 10
    NOT_SCANNED = 11
    DISABLED = 12
    NOT_STARTED = 13
    WAITING_FOR_CONFIGURATION = 14


class BackupModule(enum.IntEnum):
    """``module`` path value for protected-object listings (Cloud Backup for M365)."""

    EXCHANGE_MAILBOXES = 0
    SHAREPOINT = 1
    ONEDRIVE = 2
    M365_GROUPS = 3
    EXCHANGE_PUBLIC_FOLDERS = 5
    TEAMS = 6
    VIVA_ENGAGE = 9
    TEAMS_CHAT = 10
    POWER_BI = 11
    POWER_AUTOMATE = 12
    POWER_APPS = 14
    COPILOT_STUDIO_AGENTS = 15
