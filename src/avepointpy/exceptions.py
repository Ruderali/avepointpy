"""AvePoint exception hierarchy.

Every error raised by :class:`~avepointpy.AvePointClient` is an :class:`AvePointError`,
which is also the matching :mod:`mspcore.exceptions` class, so callers can catch either.
"""

from __future__ import annotations

from mspcore.exceptions import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    ForbiddenError,
    MSPError,
    NotFoundError,
    RateLimitError,
    ServerError,
    ValidationError,
    build_error_map,
)

__all__ = [
    "AvePointError",
    "AvePointAuthenticationError",
    "AvePointForbiddenError",
    "AvePointAPIError",
    "AvePointNotFoundError",
    "AvePointRateLimitError",
    "AvePointServerError",
    "AvePointValidationError",
    "AvePointConfigurationError",
    "ERROR_MAP",
]


class AvePointError(MSPError):
    """Base class for every avepointpy error."""


class AvePointAuthenticationError(AvePointError, AuthenticationError):
    """Token request failed or the API returned 401."""


class AvePointForbiddenError(AvePointError, ForbiddenError):
    """403: the app registration lacks the permission or customer scope."""


class AvePointAPIError(AvePointError, APIError):
    """Any other non-2xx response."""


class AvePointNotFoundError(AvePointAPIError, NotFoundError):
    """404: unknown customer, tenant or job."""


class AvePointRateLimitError(AvePointAPIError, RateLimitError):
    """429 that outlasted the client's retries."""


class AvePointServerError(AvePointAPIError, ServerError):
    """5xx from the API."""


class AvePointValidationError(AvePointError, ValidationError):
    """400, or a response the client could not parse."""


class AvePointConfigurationError(AvePointError, ConfigurationError):
    """Missing or invalid client configuration."""


ERROR_MAP = build_error_map(
    AvePointError,
    AvePointAuthenticationError,
    AvePointForbiddenError,
    AvePointAPIError,
    AvePointNotFoundError,
    AvePointRateLimitError,
    AvePointServerError,
    AvePointValidationError,
    AvePointConfigurationError,
)
