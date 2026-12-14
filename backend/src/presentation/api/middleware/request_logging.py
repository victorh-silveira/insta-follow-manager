"""Registro de requisições HTTP com correlação por X-Request-ID."""

from collections.abc import Awaitable, Callable
import logging
import time
import uuid

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.application.event_logger import emit_event
from src.infrastructure.logging.context import reset_request_id, set_request_id

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Associa um identificador à requisição e registra o acesso."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Executa a requisição associando X-Request-ID e registrando duração."""
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        token = set_request_id(request_id)
        start = time.perf_counter()

        try:
            response = await call_next(request)
        except Exception as exc:
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            emit_event(
                logger,
                logging.ERROR,
                "http.request.failed",
                "Falha inesperada ao processar a requisição HTTP",
                method=request.method,
                path=request.url.path,
                duration_ms=duration_ms,
                error_type=type(exc).__name__,
            )
            reset_request_id(token)
            raise

        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        emit_event(
            logger,
            logging.INFO,
            "http.request.completed",
            "Requisição HTTP processada",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
        )
        reset_request_id(token)
        return response
