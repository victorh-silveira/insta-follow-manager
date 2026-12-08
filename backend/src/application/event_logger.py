"""Emissão de eventos semânticos com a biblioteca padrão."""

import logging
from typing import Any


def emit_event(
    logger: logging.Logger,
    level: int,
    event: str,
    message: str,
    **fields: Any,
) -> None:
    """Registra um evento estruturado com seus campos de contexto."""
    logger.log(level, message, extra={"event": event, "fields": fields})
