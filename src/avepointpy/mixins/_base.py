"""Shared paging helpers for the Elements API.

The API uses two paging styles:

* ``pageIndex`` / ``pageSize`` query parameters (max 100), with ``data`` and
  ``metadata.totalCount`` in the body. Several "batch" endpoints are POSTs that take
  filters in a JSON body and the paging in the query string.
* ``pageSize`` (1-1000) plus an opaque ``skipToken`` returned in ``metadata.skipToken``.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional

from mspcore import ContinuationTokenPaginator, PagePaginator

API_PREFIX = "/partner/external/v3/general"

MAX_PAGE_SIZE = 100
MAX_TOKEN_PAGE_SIZE = 1000


def index_paginator(
    client: Any,
    path: str,
    *,
    method: str = "GET",
    json: Any = None,
    page_size: int = MAX_PAGE_SIZE,
    max_items: Optional[int] = None,
) -> PagePaginator:
    return PagePaginator(
        client,
        path,
        method=method,
        json=json,
        page_param="pageIndex",
        size_param="pageSize",
        page_size=min(page_size, MAX_PAGE_SIZE),
        first_page=1,
        items_key="data",
        total_key="metadata.totalCount",
        max_items=max_items,
    )


def token_paginator(
    client: Any,
    path: str,
    *,
    page_size: int = MAX_TOKEN_PAGE_SIZE,
    params: Optional[Mapping[str, Any]] = None,
    max_items: Optional[int] = None,
) -> ContinuationTokenPaginator:
    query = dict(params or {})
    query["pageSize"] = min(page_size, MAX_TOKEN_PAGE_SIZE)
    return ContinuationTokenPaginator(
        client,
        path,
        params=query,
        token_key="metadata.skipToken",
        token_param="skipToken",
        items_key="data",
        max_items=max_items,
    )
