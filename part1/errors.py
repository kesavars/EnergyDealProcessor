"""Error normalization helpers."""

from __future__ import annotations

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
)


def to_safe_error_flag(exception: BaseException) -> str:
    """Map low-level exceptions to compact, non-sensitive flags."""
    if isinstance(exception, AuthenticationError):
        return "authentication_failed:invalid or missing OPENAI_API_KEY"
    if isinstance(exception, RateLimitError):
        return "rate_limited:try again later"
    if isinstance(exception, APIStatusError):
        if exception.status_code == 401:
            return "authentication_failed:invalid or missing OPENAI_API_KEY"
        return f"api_error:HTTP_{exception.status_code}"
    if isinstance(exception, APIConnectionError):
        return "connection_failed:check network"
    if isinstance(exception, APITimeoutError):
        return "timeout:retry"

    message = str(exception)
    if len(message) > 180:
        message = message[:180] + "..."
    return f"error:{message}"
