"""Caso de uso para deixar de seguir um perfil."""

import logging

from src.application.dto.profile_dto import UnfollowResultDTO
from src.application.event_logger import emit_event
from src.domain.exceptions import NotFollowingError, ProfileNotFoundError
from src.domain.gateways.instagram_gateway import InstagramGateway
from src.domain.repositories.profile_repository import ProfileRepository

logger = logging.getLogger(__name__)


class UnfollowProfileUseCase:
    """Solicita a operação ao Instagram e atualiza o repositório."""

    def __init__(self, gateway: InstagramGateway, repository: ProfileRepository) -> None:
        self._gateway = gateway
        self._repository = repository

    def execute(self, pk: str) -> UnfollowResultDTO:
        """Deixa de seguir o perfil identificado pela chave e persiste o estado."""
        profile = self._repository.get_by_pk(pk)
        if profile is None:
            emit_event(
                logger,
                logging.WARNING,
                "relationships.unfollow.not_found",
                "Perfil a deixar de seguir não encontrado",
                pk=pk,
            )
            raise ProfileNotFoundError(f"Perfil com chave {pk!r} não encontrado.")

        if not profile.is_following:
            emit_event(
                logger,
                logging.WARNING,
                "relationships.unfollow.not_following",
                "A conta já não segue o perfil",
                pk=pk,
                username=profile.username,
            )
            raise NotFollowingError(f"A conta não segue o perfil {profile.username} (chave {pk}).")

        emit_event(
            logger,
            logging.INFO,
            "relationships.unfollow.requested",
            "Solicitando que a conta deixe de seguir o perfil",
            pk=pk,
            username=profile.username,
            bucket=profile.bucket,
            gateway_mode=self._gateway.mode_name,
        )

        self._gateway.unfollow(pk)
        profile.mark_unfollowed()

        follower_removed = False
        if profile.is_follower:
            self._gateway.remove_follower(pk)
            profile.mark_follower_removed()
            follower_removed = True
            emit_event(
                logger,
                logging.INFO,
                "relationships.unfollow.follower_also_removed",
                "Perfil também removido da lista de seguidores",
                pk=pk,
                username=profile.username,
            )

        self._repository.save(profile)

        emit_event(
            logger,
            logging.INFO,
            "relationships.unfollow.succeeded",
            "Vínculo de seguimento removido e cache atualizado",
            pk=pk,
            username=profile.username,
            bucket=profile.bucket,
            follower_removed=follower_removed,
        )

        return UnfollowResultDTO(
            pk=profile.pk,
            username=profile.username,
            full_name=profile.full_name,
            unfollowed=True,
            follower_removed=follower_removed,
        )
