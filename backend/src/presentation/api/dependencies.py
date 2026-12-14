"""Injeção de dependências para as rotas FastAPI."""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from src.application.use_cases.auth_instagram import (
    GetAuthStatusUseCase,
    LoginInstagramUseCase,
    LogoutInstagramUseCase,
)
from src.application.use_cases.get_relationship_analytics import GetRelationshipAnalyticsUseCase
from src.application.use_cases.list_profiles_by_bucket import ListProfilesByBucketUseCase
from src.application.use_cases.remove_follower import RemoveFollowerUseCase
from src.application.use_cases.sync_relationships import SyncRelationshipsUseCase
from src.application.use_cases.unfollow_profile import UnfollowProfileUseCase
from src.domain.gateways.instagram_gateway import InstagramGateway
from src.domain.repositories.profile_repository import ProfileRepository
from src.infrastructure.config.settings import Settings, get_settings
from src.infrastructure.gateways.instagrapi_gateway import InstagrapiGateway
from src.infrastructure.gateways.mock_instagram_gateway import MockInstagramGateway
from src.infrastructure.persistence.database import SQLiteDatabase
from src.infrastructure.persistence.sqlite_profile_repository import SQLiteProfileRepository


@lru_cache
def get_database() -> SQLiteDatabase:
    """Reutiliza a instância do banco SQLite."""
    settings: Settings = get_settings()
    return SQLiteDatabase(settings.sqlite_path)


@lru_cache
def get_profile_repository() -> ProfileRepository:
    """Fornece o repositório de perfis SQLite."""
    return SQLiteProfileRepository(get_database())


@lru_cache
def get_instagram_gateway() -> InstagramGateway:
    """Fornece o adaptador de Instagram configurado."""
    settings: Settings = get_settings()
    if settings.instagram_gateway == "instagrapi":
        return InstagrapiGateway(
            username=settings.ig_username,
            password=settings.ig_password,
            session_path=settings.ig_session_path,
        )
    return MockInstagramGateway()


GatewayDependency = Annotated[InstagramGateway, Depends(get_instagram_gateway)]
RepositoryDependency = Annotated[ProfileRepository, Depends(get_profile_repository)]


def get_sync_use_case(
    gateway: GatewayDependency, repository: RepositoryDependency
) -> SyncRelationshipsUseCase:
    """Fornece instância de SyncRelationshipsUseCase."""
    return SyncRelationshipsUseCase(gateway, repository)


def get_list_profiles_use_case(repository: RepositoryDependency) -> ListProfilesByBucketUseCase:
    """Fornece instância de ListProfilesByBucketUseCase."""
    return ListProfilesByBucketUseCase(repository)


def get_analytics_use_case(repository: RepositoryDependency) -> GetRelationshipAnalyticsUseCase:
    """Fornece instância de GetRelationshipAnalyticsUseCase."""
    return GetRelationshipAnalyticsUseCase(repository)


def get_unfollow_use_case(
    gateway: GatewayDependency, repository: RepositoryDependency
) -> UnfollowProfileUseCase:
    """Fornece instância de UnfollowProfileUseCase."""
    return UnfollowProfileUseCase(gateway, repository)


def get_remove_follower_use_case(
    gateway: GatewayDependency, repository: RepositoryDependency
) -> RemoveFollowerUseCase:
    """Fornece instância de RemoveFollowerUseCase."""
    return RemoveFollowerUseCase(gateway, repository)


def get_auth_status_use_case(gateway: GatewayDependency) -> GetAuthStatusUseCase:
    """Fornece instância de GetAuthStatusUseCase."""
    return GetAuthStatusUseCase(gateway)


def get_login_use_case(gateway: GatewayDependency) -> LoginInstagramUseCase:
    """Fornece instância de LoginInstagramUseCase."""
    return LoginInstagramUseCase(gateway)


def get_logout_use_case(gateway: GatewayDependency) -> LogoutInstagramUseCase:
    """Fornece instância de LogoutInstagramUseCase."""
    return LogoutInstagramUseCase(gateway)
