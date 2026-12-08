"""Porta de persistência dos perfis do Instagram."""

from abc import ABC, abstractmethod
from enum import StrEnum

from src.domain.entities.instagram_profile import InstagramProfile


class RelationshipListType(StrEnum):
    """Listas de relacionamentos disponíveis para triagem."""

    FOLLOWING = "following"
    FOLLOWERS = "followers"
    NON_FOLLOWERS = "non_followers"
    NOT_FOLLOWING_BACK = "not_following_back"


class ProfileRepository(ABC):
    """Define operações de persistência e consulta de perfis."""

    @abstractmethod
    def replace_all(self, profiles: list[InstagramProfile]) -> None:
        """Substitui os perfis locais pelos dados da sincronização."""

    @abstractmethod
    def find_by_filter(
        self,
        list_type: RelationshipListType,
        bucket: str | None = None,
        search: str | None = None,
    ) -> list[InstagramProfile]:
        """Consulta os perfis pelo tipo de lista e pelos filtros opcionais."""

    @abstractmethod
    def get_bucket_counts(self, list_type: RelationshipListType) -> dict[str, int]:
        """Conta os perfis de cada categoria para um tipo de lista."""

    @abstractmethod
    def get_by_pk(self, pk: str) -> InstagramProfile | None:
        """Localiza um perfil pela chave primária do Instagram."""

    @abstractmethod
    def save(self, profile: InstagramProfile) -> None:
        """Persiste alterações em um perfil existente."""
