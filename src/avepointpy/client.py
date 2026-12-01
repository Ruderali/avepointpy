"""The :class:`AvePointClient`."""

from __future__ import annotations

from typing import Any, ClassVar, Mapping, Optional, Sequence, Union

from mspcore import HTTPClient, SecretString

from ._version import __version__
from .auth import client_secret_auth
from .exceptions import ERROR_MAP, AvePointConfigurationError
from .mixins import CustomerMixin, JobMixin, ProtectedDataMixin

__all__ = ["AvePointClient", "DEFAULT_BASE_URL"]

#: Global Elements API endpoint. Some doc samples use regional hosts such as
#: ``https://graph-us.avepointonlineservices.com``; pass ``base_url=`` if yours differs.
DEFAULT_BASE_URL = "https://graph.avepointonlineservices.com"


class AvePointClient(CustomerMixin, JobMixin, ProtectedDataMixin, HTTPClient):
    """Read-only client for the AvePoint Elements API.

    Example:
        >>> client = AvePointClient(client_id="...", client_secret="...")
        >>> for customer in client.iter_customers():
        ...     print(customer.organization, client.protected_object_totals(customer.id))

    Args:
        client_id: Application (client) ID of the Elements API app registration.
        client_secret: Its client secret.
        base_url: API root; defaults to :data:`DEFAULT_BASE_URL`.
        token_url: OAuth2 token endpoint; see :mod:`avepointpy.auth`.
        scope: Permissions to request; defaults to the read scopes the mixins use.
        auth: A ready-made auth strategy instead of ``client_id``/``client_secret``.
        **kwargs: Passed to :class:`mspcore.HTTPClient` (``timeout``, ``max_retries``...).
    """

    error_map = ERROR_MAP
    env_prefix: ClassVar[Optional[str]] = "AVEPOINT"
    env_vars: ClassVar[Mapping[str, str]] = {
        "client_id": "CLIENT_ID",
        "client_secret": "CLIENT_SECRET",
        "base_url": "BASE_URL",
        "token_url": "TOKEN_URL",
        "scope": "SCOPE",
        "timeout": "TIMEOUT",
        "max_retries": "MAX_RETRIES",
    }
    env_required = ("client_id", "client_secret")
    user_agent = f"avepointpy/{__version__}"

    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Union[str, SecretString, None] = None,
        *,
        base_url: Optional[str] = None,
        token_url: Optional[str] = None,
        scope: Union[str, Sequence[str], None] = None,
        auth: Any = None,
        **kwargs: Any,
    ) -> None:
        if auth is None:
            if not client_id or not client_secret:
                raise AvePointConfigurationError(
                    "client_id and client_secret are required (or pass auth=)"
                )
            auth = client_secret_auth(
                client_id, client_secret, token_url=token_url, scope=scope
            )
        super().__init__(base_url or DEFAULT_BASE_URL, auth=auth, **kwargs)
        self.session.headers.setdefault("Content-Type", "application/json")
