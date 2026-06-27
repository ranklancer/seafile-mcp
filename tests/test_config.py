"""Tests for seafile_mcp.config authentication-mode handling.

Covers the new account-level API-token mode and confirms the pre-existing
account and repository-token modes remain valid (backward compatibility).
"""
from __future__ import annotations

import pytest

from seafile_mcp.config import SeafileConfig, get_config

SERVER_URL = "https://seafile.example.com"
API_TOKEN = "test-account-api-token"


class TestApiTokenAuth:
    """The new SEAFILE_API_TOKEN authentication mode."""

    def test_api_token_enables_api_token_auth(self) -> None:
        config = SeafileConfig(server_url=SERVER_URL, api_token=API_TOKEN)
        assert config.has_api_token_auth is True
        assert config.has_account_auth is False
        assert config.has_repo_token_auth is False
        assert config.api_token == API_TOKEN

    def test_api_token_alone_is_a_valid_configuration(self) -> None:
        config = SeafileConfig(server_url=SERVER_URL, api_token=API_TOKEN)
        assert config.server_url == SERVER_URL

    def test_from_env_reads_api_token(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SEAFILE_SERVER_URL", SERVER_URL)
        monkeypatch.setenv("SEAFILE_API_TOKEN", API_TOKEN)
        config = SeafileConfig.from_env()
        assert config.has_api_token_auth is True
        assert config.api_token == API_TOKEN

    def test_get_config_singleton_with_api_token(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("SEAFILE_SERVER_URL", SERVER_URL)
        monkeypatch.setenv("SEAFILE_API_TOKEN", API_TOKEN)
        assert get_config() is get_config()
        assert get_config().has_api_token_auth is True


class TestBackwardCompatibility:
    """Existing authentication modes must keep working unchanged."""

    def test_account_auth_still_supported(self) -> None:
        config = SeafileConfig(
            server_url=SERVER_URL, username="user@example.com", password="secret"
        )
        assert config.has_account_auth is True
        assert config.has_api_token_auth is False

    def test_repo_token_auth_still_supported(self) -> None:
        config = SeafileConfig(
            server_url=SERVER_URL, repo_token="repo-token", repo_id="repo-id"
        )
        assert config.has_repo_token_auth is True
        assert config.has_api_token_auth is False

    def test_no_auth_mode_raises(self) -> None:
        with pytest.raises(ValueError, match="No authentication mode configured"):
            SeafileConfig(server_url=SERVER_URL)
