"""Customers managed by the partner."""

from __future__ import annotations

from typing import Iterator, List, Optional, Sequence

from ..models import Customer
from ._base import API_PREFIX, index_paginator


class CustomerMixin:
    """``POST /customers/batch`` (permission ``elements.customers.read.all``)."""

    def iter_customers(
        self,
        customer_ids: Optional[Sequence[str]] = None,
        *,
        page_size: int = 100,
        max_items: Optional[int] = None,
    ) -> Iterator[Customer]:
        """Yield every customer in the app's customer scope, optionally filtered by id."""
        body = {"customerIds": list(customer_ids)} if customer_ids else {}
        pager = index_paginator(
            self,
            f"{API_PREFIX}/customers/batch",
            method="POST",
            json=body,
            page_size=page_size,
            max_items=max_items,
        )
        for item in pager:
            yield Customer.from_dict(item)

    def list_customers(
        self, customer_ids: Optional[Sequence[str]] = None, **kwargs: object
    ) -> List[Customer]:
        """All customers as a list. See :meth:`iter_customers`."""
        return list(self.iter_customers(customer_ids, **kwargs))  # type: ignore[arg-type]

    def get_customer(self, customer_id: str) -> Optional[Customer]:
        """One customer by id, or ``None`` if it is not in scope.

        There is no single-customer GET in the docs, so this filters the batch call.
        """
        for customer in self.iter_customers([customer_id], max_items=1):
            return customer
        return None
