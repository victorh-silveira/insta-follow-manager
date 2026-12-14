"""Adaptador do Instagram baseado em instagrapi."""

import logging
from pathlib import Path
from typing import Any

from instagrapi import Client
from instagrapi.exceptions import (
    ChallengeRequired,
    LoginRequired,
    PleaseWaitFewMinutes,
    TwoFactorRequired,
)

from src.application.event_logger import emit_event
from src.domain.exceptions import (
    ChallengeRequiredError,
    GatewayAuthError,
    GatewayError,
    RateLimitError,
    TwoFactorRequiredError,
)
from src.domain.gateways.instagram_gateway import (
    AuthAccount,
    GatewayProfile,
    InstagramGateway,
)

logger = logging.getLogger(__name__)


class InstagrapiGateway(InstagramGateway):
    """Acessa a API do Instagram com reaproveitamento de sessão."""

    def __init__(
        self,
        username: str = "",
        password: str = "",
        session_path: str = "./session.json",
    ) -> None:
        self._username = username
        self._password = password
        self._session_path = Path(session_path)
        self._client = Client()
        self._client.delay_range = [1, 3]
        self._authenticated = False
        self._account: AuthAccount | None = None

    @property
    def mode_name(self) -> str:
        """Identifica o modo do gateway."""
        return "instagrapi"

    def get_auth_status(self) -> AuthAccount:
        """Verifica ou restaura a sessão autenticada no Instagrapi."""
        if self._authenticated and self._account is not None:
            return self._account

        if not self._session_path.exists():
            return AuthAccount(is_authenticated=False)

        try:
            self._client.load_settings(self._session_path)
            session_id = getattr(self._client, "sessionid", None)
            if session_id:
                self._client.login_by_sessionid(session_id)
            info = self._client.account_info()
            self._authenticated = True
            self._account = self._build_auth_account(info, fallback_username=self._username or None)
            emit_event(
                logger,
                logging.INFO,
                "gateway.instagrapi.session_resumed",
                "Sessão do Instagram restaurada",
                username=self._account.username,
            )
            return self._account
        except Exception as exc:
            emit_event(
                logger,
                logging.WARNING,
                "gateway.instagrapi.session_invalid",
                "Sessão armazenada inválida ou expirada",
                error_type=type(exc).__name__,
            )
            self._authenticated = False
            self._account = None
            return AuthAccount(is_authenticated=False)

    def login(
        self,
        username: str,
        password: str,
        verification_code: str | None = None,
        challenge_code: str | None = None,
        session_id: str | None = None,
    ) -> AuthAccount:
        """Autentica no Instagram via credenciais, 2FA, challenge ou sessionid."""
        self._client = Client()
        self._client.delay_range = [1, 3]

        def _handle_challenge(_target_username: str, _choice: Any) -> str:
            if challenge_code:
                return challenge_code
            raise ChallengeRequiredError(
                "Instagram solicitou codigo de seguranca por e-mail/SMS. "
                "Informe o codigo de 6 digitos abaixo e tente novamente."
            )

        self._client.challenge_code_handler = _handle_challenge

        try:
            if self._session_path.exists():
                self._client.load_settings(self._session_path)
                emit_event(
                    logger,
                    logging.INFO,
                    "gateway.instagrapi.session_loaded",
                    "Configurações do dispositivo carregadas do arquivo de sessão",
                )

            if session_id:
                self._client.login_by_sessionid(session_id)
            elif verification_code:
                self._client.login(username, password, verification_code=verification_code)
            else:
                self._client.login(username, password)

            self._persist_device_settings()

            info = self._client.account_info()
            resolved_username = getattr(info, "username", None) or username
            self._username = resolved_username
            self._password = password
            self._authenticated = True
            self._account = self._build_auth_account(info, fallback_username=resolved_username)
            emit_event(
                logger,
                logging.INFO,
                "gateway.instagrapi.authenticated",
                "Autenticação no Instagram concluída",
                username=self._account.username,
            )
            return self._account
        except TwoFactorRequired as exc:
            self._persist_device_settings()
            emit_event(
                logger,
                logging.WARNING,
                "gateway.instagrapi.two_factor_required",
                "O Instagram exige o segundo fator de autenticação",
            )
            raise TwoFactorRequiredError(
                "Codigo de verificacao em duas etapas (2FA) necessario."
            ) from exc
        except ChallengeRequiredError:
            self._persist_device_settings()
            emit_event(
                logger,
                logging.WARNING,
                "gateway.instagrapi.challenge_required",
                "O Instagram exige um código de segurança",
            )
            raise
        except ChallengeRequired as exc:
            self._persist_device_settings()
            emit_event(
                logger,
                logging.WARNING,
                "gateway.instagrapi.challenge_required",
                "O Instagram exige confirmação de segurança",
            )
            raise ChallengeRequiredError(
                "Instagram solicitou confirmacao de seguranca (Checkpoint). "
                "Informe o codigo enviado por e-mail/SMS ou use o login via Session ID."
            ) from exc
        except LoginRequired as exc:
            raise GatewayAuthError("Credenciais ou sessao invalidas no Instagram.") from exc
        except PleaseWaitFewMinutes as exc:
            emit_event(
                logger,
                logging.WARNING,
                "gateway.instagrapi.rate_limited",
                "Limite de requisições atingido durante a autenticação",
            )
            raise RateLimitError("Limite de requisições atingido durante a autenticação.") from exc
        except Exception as exc:
            raise GatewayError("Falha ao autenticar no Instagram.") from exc

    def _build_auth_account(
        self,
        info: Any,
        fallback_username: str | None = None,
    ) -> AuthAccount:
        biography = getattr(info, "biography", None) or None
        media_count: int | None = None
        follower_count: int | None = None
        following_count: int | None = None
        is_private = getattr(info, "is_private", None)
        is_verified = bool(getattr(info, "is_verified", False))

        user_id = getattr(self._client, "user_id", None)
        if user_id and hasattr(self._client, "user_info"):
            try:
                user_detail = self._client.user_info(user_id)
                biography = getattr(user_detail, "biography", None) or biography
                media_count = getattr(user_detail, "media_count", None)
                follower_count = getattr(user_detail, "follower_count", None)
                following_count = getattr(user_detail, "following_count", None)
                if getattr(user_detail, "is_private", None) is not None:
                    is_private = getattr(user_detail, "is_private", None)
                is_verified = bool(getattr(user_detail, "is_verified", is_verified))
            except Exception:
                pass

        return AuthAccount(
            is_authenticated=True,
            username=getattr(info, "username", None) or fallback_username,
            full_name=getattr(info, "full_name", None) or "",
            profile_pic_url=str(info.profile_pic_url)
            if getattr(info, "profile_pic_url", None)
            else None,
            biography=biography,
            media_count=media_count,
            follower_count=follower_count,
            following_count=following_count,
            is_private=is_private,
            is_verified=is_verified,
        )

    def _persist_device_settings(self) -> None:
        self._session_path.parent.mkdir(parents=True, exist_ok=True)
        self._client.dump_settings(self._session_path)

    def logout(self) -> None:
        """Limpa a sessão em memória e remove o arquivo de sessão."""
        self._authenticated = False
        self._account = None
        self._username = ""
        self._password = ""
        self._client = Client()
        self._client.delay_range = [1, 3]
        if self._session_path.exists():
            self._session_path.unlink()

    def _ensure_authenticated(self) -> None:
        if self._authenticated:
            return
        status = self.get_auth_status()
        if status.is_authenticated:
            return
        if self._username and self._password:
            self.login(self._username, self._password)
            return
        raise GatewayAuthError("Sessao do Instagram nao autenticada. Faca login primeiro.")

    def fetch_following(self) -> list[GatewayProfile]:
        """Lista as contas seguidas pelo usuário autenticado."""
        self._ensure_authenticated()
        try:
            user_id = self._client.user_id
            raw_users = self._client.user_following(user_id, use_cache=False, amount=0)
            return [self._map_user(user) for user in raw_users.values()]
        except PleaseWaitFewMinutes as exc:
            raise RateLimitError("Limite de consultas de contas seguidas atingido.") from exc
        except Exception as exc:
            raise GatewayError("Falha ao consultar contas seguidas.") from exc

    def fetch_followers(self) -> list[GatewayProfile]:
        """Lista seguidores combinando endpoints v1 e private_gql."""
        self._ensure_authenticated()
        user_id = self._client.user_id
        merged: dict[str, GatewayProfile] = {}
        last_error: Exception | None = None
        succeeded = False

        for source_name, loader in (
            ("v1", self._client.user_followers_v1),
            ("private_gql", self._client.user_followers_private_gql),
        ):
            try:
                raw_users = loader(user_id, amount=0)
                succeeded = True
                for user in raw_users:
                    profile = self._map_user(user)
                    merged.setdefault(profile.pk, profile)
            except PleaseWaitFewMinutes as exc:
                raise RateLimitError(
                    f"Limite de consultas de seguidores atingido ({source_name})."
                ) from exc
            except Exception as exc:
                last_error = exc
                emit_event(
                    logger,
                    logging.WARNING,
                    "gateway.instagrapi.followers_source_failed",
                    "Falha ao consultar seguidores pela fonte selecionada",
                    source=source_name,
                    error_type=type(exc).__name__,
                )

        if not succeeded:
            raise GatewayError("Falha ao consultar seguidores.") from last_error

        return list(merged.values())

    def unfollow(self, pk: str) -> None:
        """Deixa de seguir o perfil informado."""
        self._ensure_authenticated()
        try:
            self._client.user_unfollow(int(pk))
        except PleaseWaitFewMinutes as exc:
            raise RateLimitError(f"Limite atingido ao deixar de seguir o perfil {pk}.") from exc
        except Exception as exc:
            raise GatewayError(f"Falha ao deixar de seguir o perfil {pk}.") from exc

    def remove_follower(self, pk: str) -> None:
        """Remove o seguidor informado da conta."""
        self._ensure_authenticated()
        try:
            self._client.user_remove_follower(str(pk))
        except PleaseWaitFewMinutes as exc:
            raise RateLimitError(f"Limite atingido ao remover o seguidor {pk}.") from exc
        except Exception as exc:
            raise GatewayError(f"Falha ao remover o seguidor {pk}.") from exc

    @staticmethod
    def _map_user(user: Any) -> GatewayProfile:
        return GatewayProfile(
            pk=str(user.pk),
            username=user.username or "",
            full_name=user.full_name or "",
            profile_pic_url=str(user.profile_pic_url) if user.profile_pic_url else None,
            is_verified=bool(getattr(user, "is_verified", False)),
        )
