"""Contexto de correlação por requisição."""

from contextvars import ContextVar, Token

_request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)


def get_request_id() -> str | None:
    """Obtém o identificador da requisição atual, quando disponível."""
    return _request_id_var.get()


def set_request_id(request_id: str) -> Token[str | None]:
    """Associa o identificador ao contexto atual."""
    return _request_id_var.set(request_id)


def reset_request_id(token: Token[str | None]) -> None:
    """Restaura o contexto de correlação anterior."""
    _request_id_var.reset(token)
