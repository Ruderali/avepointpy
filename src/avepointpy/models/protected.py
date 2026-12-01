"""Protected-data models (seat and object counts)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from mspcore import FromDictMixin, model_field

__all__ = ["BackupOverview", "ProtectedObject", "UserProtectionStatus", "ModuleProtection"]


@dataclass
class BackupOverview(FromDictMixin):
    """Per-module Cloud Backup for M365 totals for a customer tenant.

    ``last_run_time`` is kept as a string: the docs call it ISO 8601 but the sample is
    not (``MM/DD/YYYYTHH:MM:SSZ``), so parse it yourself if you need it. Data sizes are
    display strings such as ``"0 GB"``.
    """

    customer_id: Optional[str] = None
    tenant_id: Optional[str] = None
    customer: Optional[str] = None
    service_type: Optional[str] = None
    service_module: Optional[str] = None
    last_run_time: Optional[str] = None
    total_scanned_objects: Optional[int] = None
    total_protected_objects: Optional[int] = None
    data_size_stored_in_avepoint: Optional[str] = model_field(
        alias="dataSizeStoredInAvePoint", default=None
    )
    data_size_stored_in_byos: Optional[str] = model_field(
        alias="dataSizeStoredInBYOS", default=None
    )


@dataclass
class ProtectedObject(FromDictMixin):
    """A protected mailbox, site, OneDrive, team, etc. ``size`` is in bytes."""

    display_name: Optional[str] = None
    mailbox_type: Optional[str] = None
    container_name: Optional[str] = None
    tenant_id: Optional[str] = None
    size: Optional[int] = None


@dataclass
class ModuleProtection(FromDictMixin):
    """Protection state of one module for a user (``module``: 0 mailbox, 2 OneDrive)."""

    module: Optional[int] = None
    is_protected: Optional[bool] = None


@dataclass
class UserProtectionStatus(FromDictMixin):
    """Whether a tenant user's mailbox / OneDrive is protected."""

    user_id: Optional[str] = None
    email: Optional[str] = None
    display_name: Optional[str] = None
    module_status: List[ModuleProtection] = field(default_factory=list)

    @property
    def is_protected(self) -> bool:
        """True if any module is protected (a user counts as a protected seat)."""
        return any(m.is_protected for m in self.module_status)
