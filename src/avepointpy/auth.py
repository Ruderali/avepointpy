"""Authentication for the Elements API.

The Elements API uses an OAuth2 client-credentials token issued for an app registered in
Elements (Settings > API app registration). An app can hold a client secret, a
certificate, or both.

* :func:`client_secret_auth` is supported and tested.
* :class:`CertificateAuth` is a stub. Certificate apps sign a JWT client assertion
  (RFC 7523) with the private key, but the public docs do not spell out the assertion
  claims, so it raises ``NotImplementedError`` until that is confirmed.

Token URL and scopes:
    ``DEFAULT_TOKEN_URL`` is a best guess at AvePoint's identity service; the Elements
    pages reviewed did not state it. Override it with ``token_url=`` (or
    ``AVEPOINT_TOKEN_URL``) if your registration page shows a different one.
"""

from __future__ import annotations

from typing import Any, Optional, Sequence, Union

from mspcore import OAuth2ClientCredentials, SecretString

from .exceptions import AvePointConfigurationError

__all__ = [
    "DEFAULT_TOKEN_URL",
    "DEFAULT_SCOPES",
    "client_secret_auth",
    "CertificateAuth",
]

#: Guessed token endpoint (see module docstring).
DEFAULT_TOKEN_URL = "https://identity.avepointonlineservices.com/connect/token"

#: Read-only permissions the MVP mixins need.
DEFAULT_SCOPES = (
    "elements.customers.read.all",
    "elements.jobs.read.all",
    "elements.cbprotected.read.all",
)


def client_secret_auth(
    client_id: str,
    client_secret: Union[str, SecretString],
    *,
    token_url: Optional[str] = None,
    scope: Union[str, Sequence[str], None] = None,
    **kwargs: Any,
) -> OAuth2ClientCredentials:
    """Build a cached client-credentials auth strategy from an app id and secret.

    Args:
        client_id: Application (client) ID from the app registration details page.
        client_secret: The client secret value (shown once, at creation).
        token_url: Token endpoint; defaults to :data:`DEFAULT_TOKEN_URL`.
        scope: Space-separated string or list; defaults to :data:`DEFAULT_SCOPES`.
        **kwargs: Passed to :class:`mspcore.OAuth2ClientCredentials`
            (``expiry_leeway``, ``timeout``, ...).
    """
    if scope is None:
        scope = list(DEFAULT_SCOPES)
    elif not isinstance(scope, str):
        scope = list(scope)
    return OAuth2ClientCredentials(
        token_url or DEFAULT_TOKEN_URL,
        client_id=client_id,
        client_secret=client_secret,
        scope=scope,
        **kwargs,
    )


class CertificateAuth:
    """Placeholder for certificate (JWT client assertion) authentication.

    Not implemented: the assertion format AvePoint expects is not documented publicly.
    Use a client secret for now. Constructing this raises ``NotImplementedError`` so the
    gap is obvious rather than failing later at the token endpoint.
    """

    def __init__(self, client_id: str, certificate_path: str, **_: Any) -> None:
        if not client_id or not certificate_path:
            raise AvePointConfigurationError("client_id and certificate_path are required")
        raise NotImplementedError(
            "Certificate auth is not implemented yet; use client_secret_auth()"
        )
