"""Tests for server.get_client authentication wiring.

Confirms account-level API-token auth is selected (and preferred) when
configured, and that account auth remains the selection when only a username
and password are provided. The client's auth methods are mocked so no network
access occurs.
"""
from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from seafile_mcp import server

SERVER_URL = "https://seafile.example.com"
API_TOKEN = "test-account-api-token"


@pytest.fixture(autouse=True)
def _reset_server_client(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clear the cached module-level client before each test."""
    monkeypatch.setattr(server, "_client", None)


async def test_get_client_prefers_api_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SEAFILE_SERVER_URL", SERVER_URL)
    monkeypatch.setenv("SEAFILE_API_TOKEN", API_TOKEN)

    auth_with_token = AsyncMock()
    auth_with_password = AsyncMock()
    auth_with_repo_token = AsyncMock()
    monkeypatch.setattr(server.SeafileClient, "auth_with_token", auth_with_token)
    monkeypatch.setattr(server.SeafileClient, "auth_with_password", auth_with_password)
    monkeypatch.setattr(server.SeafileClient, "auth_with_repo_token", auth_with_repo_token)

    client = await server.get_client()
    try:
        auth_with_token.assert_awaited_once_with(API_TOKEN)
        auth_with_password.assert_not_called()
        auth_with_repo_token.assert_not_called()
    finally:
        await client.close()


async def test_get_client_still_supports_account_auth(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SEAFILE_SERVER_URL", SERVER_URL)
    monkeypatch.setenv("SEAFILE_USERNAME", "user@example.com")
    monkeypatch.setenv("SEAFILE_PASSWORD", "secret")

    auth_with_token = AsyncMock()
    auth_with_password = AsyncMock()
    monkeypatch.setattr(server.SeafileClient, "auth_with_token", auth_with_token)
    monkeypatch.setattr(server.SeafileClient, "auth_with_password", auth_with_password)

    client = await server.get_client()
    try:
        auth_with_password.assert_awaited_once_with("user@example.com", "secret")
        auth_with_token.assert_not_called()
    finally:
        await client.close()
