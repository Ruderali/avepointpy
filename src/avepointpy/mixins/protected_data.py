"""Protected data: overview totals, protected objects and user seats.

Permission ``elements.cbprotected.read.all``.
"""

from __future__ import annotations

from typing import Any, Dict, Iterator, List, Optional, Sequence

from ..models import BackupOverview, ProtectedObject, UserProtectionStatus
from ._base import API_PREFIX, index_paginator, token_paginator


class ProtectedDataMixin:
    """Counts of what Cloud Backup for Microsoft 365 protects for a customer."""

    def list_backup_overview(self, customer_id: str, *, page_size: int = 100) -> List[BackupOverview]:
        """Per-module scanned/protected totals (``GET .../cloud-backup-m365/overview``)."""
        pager = index_paginator(
            self,
            f"{API_PREFIX}/customers/{customer_id}/cloud-backup-m365/overview",
            page_size=page_size,
        )
        return [BackupOverview.from_dict(item) for item in pager]

    def protected_object_totals(self, customer_id: str) -> Dict[str, int]:
        """``{service_module: total_protected_objects}`` summed across tenants."""
        totals: Dict[str, int] = {}
        for row in self.list_backup_overview(customer_id):
            key = row.service_module or "unknown"
            totals[key] = totals.get(key, 0) + (row.total_protected_objects or 0)
        return totals

    def iter_protected_objects(
        self,
        customer_id: str,
        module: int,
        *,
        page_size: int = 1000,
        max_items: Optional[int] = None,
    ) -> Iterator[ProtectedObject]:
        """Yield protected objects for one module (see :class:`~avepointpy.models.BackupModule`)."""
        pager = token_paginator(
            self,
            f"{API_PREFIX}/customers/{customer_id}/m365/backup/modules/{int(module)}"
            "/protected-objects",
            page_size=page_size,
            max_items=max_items,
        )
        for item in pager:
            yield ProtectedObject.from_dict(item)

    def count_protected_objects(self, customer_id: str, module: int) -> Optional[int]:
        """``metadata.totalCount`` for a module, from a single one-item request."""
        body: Any = self.get(  # type: ignore[attr-defined]
            f"{API_PREFIX}/customers/{customer_id}/m365/backup/modules/{int(module)}"
            "/protected-objects",
            params={"pageSize": 1},
        )
        total = (body or {}).get("metadata", {}).get("totalCount") if isinstance(body, dict) else None
        try:
            return int(total) if total is not None else None
        except (TypeError, ValueError):
            return None

    def iter_user_protection(
        self,
        customer_id: str,
        tenant_id: str,
        user_emails: Optional[Sequence[str]] = None,
        *,
        page_size: int = 100,
        max_items: Optional[int] = None,
    ) -> Iterator[UserProtectionStatus]:
        """Yield each tenant user's mailbox/OneDrive protection status."""
        body = {"userEmails": list(user_emails)} if user_emails else {}
        pager = index_paginator(
            self,
            f"{API_PREFIX}/customers/{customer_id}/tenants/{tenant_id}/cloud-backup-m365/users/batch",
            method="POST",
            json=body,
            page_size=page_size,
            max_items=max_items,
        )
        for item in pager:
            yield UserProtectionStatus.from_dict(item)

    def count_protected_users(self, customer_id: str, tenant_id: str) -> int:
        """Users with at least one protected module (a seat count)."""
        return sum(1 for u in self.iter_user_protection(customer_id, tenant_id) if u.is_protected)
