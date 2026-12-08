"""Entidade de domínio do perfil do Instagram."""

from dataclasses import dataclass

from src.domain.exceptions import NotFollowerError, NotFollowingError
from src.domain.value_objects.name_bucket import NameBucket, normalize_for_sort


@dataclass
class InstagramProfile:
    """Representa um perfil e seu vínculo com a conta autenticada."""

    pk: str
    username: str
    full_name: str
    profile_pic_url: str | None = None
    is_following: bool = False
    is_follower: bool = False
    is_verified: bool = False

    @property
    def bucket(self) -> str:
        """Obtém a categoria a partir de full_name."""
        return NameBucket.from_display_name(self.full_name).value

    @property
    def sort_key(self) -> tuple[str, str]:
        """Ordena pelo nome completo normalizado e depois pelo nome de usuário."""
        return (normalize_for_sort(self.full_name), self.username.casefold())

    def mark_unfollowed(self) -> None:
        """Marca o perfil como não seguido após a confirmação do Instagram."""
        if not self.is_following:
            raise NotFollowingError(
                f"O perfil {self.username} (chave {self.pk}) não consta na lista de contas seguidas."
            )
        self.is_following = False

    def mark_follower_removed(self) -> None:
        """Atualiza o vínculo após a remoção do seguidor."""
        if not self.is_follower:
            raise NotFollowerError(
                f"O perfil {self.username} (chave {self.pk}) não consta na lista de seguidores."
            )
        self.is_follower = False
