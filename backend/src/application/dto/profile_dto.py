"""Objetos de transferência de dados da aplicação."""

from dataclasses import dataclass

from src.domain.entities.instagram_profile import InstagramProfile


@dataclass(frozen=True)
class ProfileDTO:
    """Representação de um perfil para a camada de apresentação."""

    pk: str
    username: str
    full_name: str
    bucket: str
    profile_pic_url: str | None
    is_following: bool
    is_follower: bool
    is_verified: bool

    @classmethod
    def from_entity(cls, entity: InstagramProfile) -> "ProfileDTO":
        """Converte a entidade em ProfileDTO."""
        return cls(
            pk=entity.pk,
            username=entity.username,
            full_name=entity.full_name,
            bucket=entity.bucket,
            profile_pic_url=entity.profile_pic_url,
            is_following=entity.is_following,
            is_follower=entity.is_follower,
            is_verified=entity.is_verified,
        )


@dataclass(frozen=True)
class SyncResultDTO:
    """Resumo da sincronização de relacionamentos."""

    total_profiles: int
    following_count: int
    followers_count: int
    non_followers_count: int
    gateway_mode: str


@dataclass(frozen=True)
class ListProfilesResultDTO:
    """Lista de perfis filtrados com totais por categoria."""

    profiles: list[ProfileDTO]
    bucket_counts: dict[str, int]
    total_in_list: int


@dataclass(frozen=True)
class UnfollowResultDTO:
    """Resultado da operação de deixar de seguir."""

    pk: str
    username: str
    full_name: str
    unfollowed: bool
    follower_removed: bool = False


@dataclass(frozen=True)
class RemoveFollowerResultDTO:
    """Resultado da remoção de um seguidor."""

    pk: str
    username: str
    full_name: str
    removed: bool


@dataclass(frozen=True)
class AuthStatusDTO:
    """Estado da sessão ativa no Instagram."""

    authenticated: bool
    gateway_mode: str
    username: str | None = None
    full_name: str | None = None
    profile_pic_url: str | None = None
    biography: str | None = None
    media_count: int | None = None
    follower_count: int | None = None
    following_count: int | None = None
    is_private: bool | None = None
    is_verified: bool = False


@dataclass(frozen=True)
class BucketCountDTO:
    """Quantidade de perfis em uma categoria."""

    bucket: str
    count: int


@dataclass(frozen=True)
class RelationshipAnalyticsDTO:
    """Indicadores calculados a partir dos perfis armazenados."""

    total_cached: int
    following_count: int
    followers_count: int
    mutual_count: int
    non_followers_count: int
    not_following_back_count: int
    follow_back_rate: float
    follower_following_ratio: float
    verified_following_count: int
    verified_followers_count: int
    nameless_profiles_count: int
    top_buckets: list[BucketCountDTO]
