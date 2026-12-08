"""Rota de verificação de saúde."""

from fastapi import APIRouter, Depends

from src.domain.gateways.instagram_gateway import InstagramGateway
from src.presentation.api.dependencies import get_instagram_gateway

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health_check(
    gateway: InstagramGateway = Depends(get_instagram_gateway),
) -> dict[str, str]:
    """Informa a saúde do serviço e o adaptador ativo."""
    return {"status": "ok", "gateway_mode": gateway.mode_name}
