"""Esquemas de dados da API REST."""

from pydantic import BaseModel


class ProfileResponse(BaseModel):
    """Perfil serializado para o frontend."""

    pk: str
    username: str
    full_name: str
    bucket: str
    profile_pic_url: str | None
    is_following: bool
    is_follower: bool
    is_verified: bool


class SyncResponse(BaseModel):
    """Resposta da sincronização de relacionamentos."""

    total_profiles: int
    following_count: int
    followers_count: int
    non_followers_count: int
    gateway_mode: str


class ListProfilesResponse(BaseModel):
    """Resposta da consulta de perfis filtrados."""

    profiles: list[ProfileResponse]
    bucket_counts: dict[str, int]
    total_in_list: int


class UnfollowResponse(BaseModel):
    """Resposta da operação de deixar de seguir."""

    pk: str
    username: str
    full_name: str
    unfollowed: bool
    follower_removed: bool = False


class RemoveFollowerResponse(BaseModel):
    """Resposta da remoção de um seguidor."""

    pk: str
    username: str
    full_name: str
    removed: bool


class LoginRequest(BaseModel):
    """Credenciais enviadas pelo formulário de autenticação."""

    username: str = ""
    password: str = ""
    verification_code: str | None = None
    challenge_code: str | None = None
    session_id: str | None = None


class AuthStatusResponse(BaseModel):
    """Estado da sessão autenticada."""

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


class BucketCountResponse(BaseModel):
    """Total de perfis em uma categoria."""

    bucket: str
    count: int


class RelationshipAnalyticsResponse(BaseModel):
    """Indicadores agregados para o painel inicial."""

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
    top_buckets: list[BucketCountResponse]
