"""Tests for SeafileClient authentication.

Focused on the new account-level API-token path (auth_with_token) and on
confirming that the existing password and repository-token paths are
unaffected. The Seafile REST API is mocked at the client's request boundary,
so no network access is performed.
"""
from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock

import pytest

from seafile_mcp.client import SeafileAPIError, SeafileClient

SERVER_URL = "https://seafile.example.com"
API_TOKEN = "test-account-api-token"


async def test_auth_with_token_sets_account_token() -> None:
    client = SeafileClient(SERVER_URL)
    try:
        await client.auth_with_token(API_TOKEN)
        assert client.is_authenticated is True
        assert client.is_repo_token_auth is False
        assert client._get_headers() == {"Authorization": f"Token {API_TOKEN}"}
    finally:
        await client.close()


async def test_auth_with_token_makes_no_network_call() -> None:
    client = SeafileClient(SERVER_URL)
    mock_request = AsyncMock(side_effect=AssertionError("no network call expected"))
    client._request = mock_request
    try:
        await client.auth_with_token(API_TOKEN)
        mock_request.assert_not_called()
    finally:
        await client.close()


async def test_auth_with_token_rejects_empty_token() -> None:
    client = SeafileClient(SERVER_URL)
    try:
        with pytest.raises(SeafileAPIError, match="must not be empty"):
            await client.auth_with_token("")
        assert client.is_authenticated is False
    finally:
        await client.close()


async def test_auth_with_token_overrides_repo_token() -> None:
    client = SeafileClient(SERVER_URL)
    try:
        await client.auth_with_repo_token("repo-token", "repo-id")
        assert client.is_repo_token_auth is True
        await client.auth_with_token(API_TOKEN)
        assert client.is_repo_token_auth is False
        assert client.is_authenticated is True
        assert client._get_headers() == {"Authorization": f"Token {API_TOKEN}"}
    finally:
        await client.close()


async def test_auth_with_password_still_works() -> None:
    client = SeafileClient(SERVER_URL)

    class _Response:
        @staticmethod
        def json() -> dict[str, Any]:
            return {"token": "issued-by-server"}

    mock_request = AsyncMock(return_value=_Response())
    client._request = mock_request
    try:
        await client.auth_with_password("user@example.com", "password")
        assert client.is_authenticated is True
        assert client.is_repo_token_auth is False
        assert client._get_headers() == {"Authorization": "Token issued-by-server"}
        mock_request.assert_awaited_once()
    finally:
        await client.close()
