"""Python client for the AvePoint Elements (Cloud Backup) API."""

import logging

from ._version import __version__
from .auth import DEFAULT_SCOPES, DEFAULT_TOKEN_URL, CertificateAuth, client_secret_auth
from .client import DEFAULT_BASE_URL, AvePointClient
from .exceptions import (
    AvePointAPIError,
    AvePointAuthenticationError,
    AvePointConfigurationError,
    AvePointError,
    AvePointForbiddenError,
    AvePointNotFoundError,
    AvePointRateLimitError,
    AvePointServerError,
    AvePointValidationError,
)

logging.getLogger(__name__).addHandler(logging.NullHandler())

__all__ = [
    "__version__",
    "AvePointClient",
    "DEFAULT_BASE_URL",
    "DEFAULT_TOKEN_URL",
    "DEFAULT_SCOPES",
    "client_secret_auth",
    "CertificateAuth",
    "AvePointError",
    "AvePointAuthenticationError",
    "AvePointForbiddenError",
    "AvePointAPIError",
    "AvePointNotFoundError",
    "AvePointRateLimitError",
    "AvePointServerError",
    "AvePointValidationError",
    "AvePointConfigurationError",
]
