"""Application middleware."""

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log incoming HTTP requests."""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        return response
