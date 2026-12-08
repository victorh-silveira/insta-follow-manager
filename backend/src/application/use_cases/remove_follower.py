"""Remoção de seguidores da conta autenticada."""

import logging

from src.application.dto.profile_dto import RemoveFollowerResultDTO
from src.application.event_logger import emit_event
from src.domain.exceptions import NotFollowerError, ProfileNotFoundError
from src.domain.gateways.instagram_gateway import InstagramGateway
from src.domain.repositories.profile_repository import ProfileRepository

logger = logging.getLogger(__name__)


class RemoveFollowerUseCase:
    """Solicita a remoção e atualiza o repositório."""

    def __init__(self, gateway: InstagramGateway, repository: ProfileRepository) -> None:
        self._gateway = gateway
        self._repository = repository

    def execute(self, pk: str) -> RemoveFollowerResultDTO:
        """Remove o seguidor identificado pela chave e persiste o estado."""
        profile = self._repository.get_by_pk(pk)
        if profile is None:
            emit_event(
                logger,
                logging.WARNING,
                "relationships.remove_follower.not_found",
                "Perfil a remover da lista de seguidores não encontrado",
                pk=pk,
            )
            raise ProfileNotFoundError(f"Perfil com chave {pk!r} não encontrado.")

        if not profile.is_follower:
            emit_event(
                logger,
                logging.WARNING,
                "relationships.remove_follower.not_follower",
                "O perfil não é seguidor da conta",
                pk=pk,
                username=profile.username,
            )
            raise NotFollowerError(f"O perfil {profile.username} (chave {pk}) não é seguidor.")

        emit_event(
            logger,
            logging.INFO,
            "relationships.remove_follower.requested",
            "Solicitando a remoção do seguidor",
            pk=pk,
            username=profile.username,
            bucket=profile.bucket,
            gateway_mode=self._gateway.mode_name,
        )

        self._gateway.remove_follower(pk)
        profile.mark_follower_removed()
        self._repository.save(profile)

        emit_event(
            logger,
            logging.INFO,
            "relationships.remove_follower.succeeded",
            "Seguidor removido e cache atualizado",
            pk=pk,
            username=profile.username,
            bucket=profile.bucket,
        )

        return RemoveFollowerResultDTO(
            pk=profile.pk,
            username=profile.username,
            full_name=profile.full_name,
            removed=True,
        )
