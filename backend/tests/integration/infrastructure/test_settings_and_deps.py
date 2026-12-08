"""Testes de configurações e composição de dependências."""

from pathlib import Path

import pytest

from src.infrastructure.config.settings import Settings
from src.infrastructure.gateways.instagrapi_gateway import InstagrapiGateway
from src.presentation.api import dependencies


def test_settings_sqlite_path_fallback() -> None:
    default_settings = Settings()
    assert default_settings.database_url == "sqlite:///./data/insta_manager.db"
    assert default_settings.ig_session_path == "./data/session.json"

    s = Settings(database_url="/tmp/custom.db")
    assert s.sqlite_path == "/tmp/custom.db"


def test_get_instagram_gateway_instagrapi_branch(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    dependencies.get_instagram_gateway.cache_clear()
    custom_settings = Settings(
        instagram_gateway="instagrapi",
        ig_username="u",
        ig_password="p",
        ig_session_path=str(tmp_path / "s.json"),
    )
    monkeypatch.setattr(dependencies, "get_settings", lambda: custom_settings)
    gw = dependencies.get_instagram_gateway()
    assert isinstance(gw, InstagrapiGateway)
    assert dependencies.get_auth_status_use_case(gw) is not None
    assert dependencies.get_login_use_case(gw) is not None
    assert dependencies.get_logout_use_case(gw) is not None
    dependencies.get_instagram_gateway.cache_clear()


def test_composicao_padrao_usa_banco_temporario_e_gateway_simulado(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    arquivo = tmp_path / "perfis.db"
    settings = Settings(database_url=f"sqlite:///{arquivo}", instagram_gateway="mock")
    monkeypatch.setattr(dependencies, "get_settings", lambda: settings)
    provedores = (
        dependencies.get_database,
        dependencies.get_profile_repository,
        dependencies.get_instagram_gateway,
    )
    for provedor in provedores:
        provedor.cache_clear()
    try:
        assert dependencies.get_profile_repository() is not None
        assert arquivo.is_file()
        assert dependencies.get_instagram_gateway().mode_name == "mock"
    finally:
        for provedor in provedores:
            provedor.cache_clear()
