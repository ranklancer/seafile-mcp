"""Shared pytest fixtures for the Seafile MCP test suite.

These fixtures isolate every test from any Seafile configuration present in the
host environment, so tests are deterministic and never depend on real
credentials.
"""
from __future__ import annotations

from collections.abc import Iterator

import pytest

from seafile_mcp import config as config_module

_SEAFILE_ENV_VARS = (
    "SEAFILE_SERVER_URL",
    "SEAFILE_USERNAME",
    "SEAFILE_PASSWORD",
    "SEAFILE_API_TOKEN",
    "SEAFILE_REPO_TOKEN",
    "SEAFILE_REPO_ID",
    "SEAFILE_MAX_READ_SIZE",
    "SEAFILE_MAX_WRITE_SIZE",
    "SEAFILE_TIMEOUT",
)


@pytest.fixture(autouse=True)
def _clean_seafile_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Remove Seafile env vars, disable .env loading, and reset cached config."""
    for name in _SEAFILE_ENV_VARS:
        monkeypatch.delenv(name, raising=False)
    # Prevent a stray local .env file from influencing configuration tests.
    monkeypatch.setattr(config_module, "load_dotenv", lambda *args, **kwargs: None)
    config_module.reset_config()
    yield
    config_module.reset_config()
