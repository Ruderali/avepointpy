"""Customer models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from mspcore import FromDictMixin

__all__ = ["Customer", "CustomerTenant"]


@dataclass
class CustomerTenant(FromDictMixin):
    """A Microsoft 365 tenant attached to a customer."""

    id: str
    name: Optional[str] = None


@dataclass
class Customer(FromDictMixin):
    """A customer managed by the partner.

    ``job_status`` and ``management_mode`` are raw codes; see
    :class:`~avepointpy.models.CustomerJobStatus` and
    :class:`~avepointpy.models.ManagementMode`.
    """

    id: str
    organization: Optional[str] = None
    owner_email: Optional[str] = None
    job_status: Optional[int] = None
    country_or_region: Optional[str] = None
    management_mode: Optional[int] = None
    tenants: List[CustomerTenant] = field(default_factory=list)

    @property
    def tenant_ids(self) -> List[str]:
        return [t.id for t in self.tenants]
