"""Casos de uso de autenticação e sessão do Instagram."""

import logging

from src.application.dto.profile_dto import AuthStatusDTO
from src.application.event_logger import emit_event
from src.domain.gateways.instagram_gateway import AuthAccount, InstagramGateway

logger = logging.getLogger(__name__)


def _to_dto(account: AuthAccount, gateway_mode: str) -> AuthStatusDTO:
    return AuthStatusDTO(
        authenticated=account.is_authenticated,
        gateway_mode=gateway_mode,
        username=account.username,
        full_name=account.full_name,
        profile_pic_url=account.profile_pic_url,
        biography=account.biography,
        media_count=account.media_count,
        follower_count=account.follower_count,
        following_count=account.following_count,
        is_private=account.is_private,
        is_verified=account.is_verified,
    )


class GetAuthStatusUseCase:
    """Consulta o estado da sessão atual."""

    def __init__(self, gateway: InstagramGateway) -> None:
        self._gateway = gateway

    def execute(self) -> AuthStatusDTO:
        """Retorna o status atual de autenticação."""
        account = self._gateway.get_auth_status()
        return _to_dto(account, self._gateway.mode_name)


class LoginInstagramUseCase:
    """Autentica a conta e persiste a sessão."""

    def __init__(self, gateway: InstagramGateway) -> None:
        self._gateway = gateway

    def execute(
        self,
        username: str = "",
        password: str = "",
        verification_code: str | None = None,
        challenge_code: str | None = None,
        session_id: str | None = None,
    ) -> AuthStatusDTO:
        """Executa login com credenciais ou sessionid."""
        cleaned_user = username.strip().lstrip("@")
        cleaned_session_id = session_id.strip() if session_id else None
        if not cleaned_session_id and (not cleaned_user or not password):
            raise ValueError("Usuario e senha do Instagram sao obrigatorios.")

        emit_event(
            logger,
            logging.INFO,
            "auth.instagram.login_started",
            "Autenticando a conta no Instagram",
            username=cleaned_user or "sessionid",
            gateway_mode=self._gateway.mode_name,
            auth_method="sessionid" if cleaned_session_id else "credentials",
        )
        account = self._gateway.login(
            username=cleaned_user,
            password=password,
            verification_code=verification_code.strip() if verification_code else None,
            challenge_code=challenge_code.strip() if challenge_code else None,
            session_id=cleaned_session_id,
        )
        emit_event(
            logger,
            logging.INFO,
            "auth.instagram.login_succeeded",
            "Conta autenticada no Instagram",
            username=account.username,
            gateway_mode=self._gateway.mode_name,
        )
        return _to_dto(account, self._gateway.mode_name)


class LogoutInstagramUseCase:
    """Encerra a sessão e remove os dados persistidos."""

    def __init__(self, gateway: InstagramGateway) -> None:
        self._gateway = gateway

    def execute(self) -> AuthStatusDTO:
        """Encerra a sessão autenticada no gateway."""
        self._gateway.logout()
        emit_event(
            logger,
            logging.INFO,
            "auth.instagram.logged_out",
            "Sessão do Instagram encerrada",
            gateway_mode=self._gateway.mode_name,
        )
        return AuthStatusDTO(
            authenticated=False,
            gateway_mode=self._gateway.mode_name,
        )
