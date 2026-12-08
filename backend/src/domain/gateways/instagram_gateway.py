"""Porta de comunicação com o Instagram."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class GatewayProfile:
    """Dados de perfil retornados pelo adaptador."""

    pk: str
    username: str
    full_name: str
    profile_pic_url: str | None = None
    is_verified: bool = False


@dataclass(frozen=True)
class AuthAccount:
    """Resumo da conta autenticada informado pelo adaptador."""

    is_authenticated: bool
    username: str | None = None
    full_name: str | None = None
    profile_pic_url: str | None = None
    biography: str | None = None
    media_count: int | None = None
    follower_count: int | None = None
    following_count: int | None = None
    is_private: bool | None = None
    is_verified: bool = False


class InstagramGateway(ABC):
    """Contrato de autenticação e gerenciamento de relacionamentos."""

    @property
    @abstractmethod
    def mode_name(self) -> str:
        """Identifica o adaptador ativo, como mock ou instagrapi."""

    @abstractmethod
    def get_auth_status(self) -> AuthAccount:
        """Consulta o estado de autenticação da sessão."""

    @abstractmethod
    def login(
        self,
        username: str,
        password: str,
        verification_code: str | None = None,
        challenge_code: str | None = None,
        session_id: str | None = None,
    ) -> AuthAccount:
        """Autentica a conta e persiste o estado da sessão."""

    @abstractmethod
    def logout(self) -> None:
        """Invalida e remove a sessão ativa."""

    @abstractmethod
    def fetch_following(self) -> list[GatewayProfile]:
        """Obtém as contas seguidas pelo usuário autenticado."""

    @abstractmethod
    def fetch_followers(self) -> list[GatewayProfile]:
        """Obtém os seguidores da conta autenticada."""

    @abstractmethod
    def unfollow(self, pk: str) -> None:
        """Solicita ao Instagram que deixe de seguir o perfil indicado."""

    @abstractmethod
    def remove_follower(self, pk: str) -> None:
        """Remove o perfil indicado dos seguidores da conta autenticada."""
