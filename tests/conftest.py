"""Shared fixtures."""

from __future__ import annotations

from collections.abc import Iterator
from unittest.mock import PropertyMock, patch

import pytest

from custom_components.chernivtsi_outages.const import DOMAIN

from .helpers import FakeWeb


@pytest.fixture
def web() -> FakeWeb:
    fake = FakeWeb()

    async def fetch(_client, url: str) -> str:
        return await fake.fetch(url)

    with patch("custom_components.chernivtsi_outages.api.Client.fetch", fetch):
        yield fake


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    return


@pytest.fixture
def entity_registry_enabled_by_default():
    with patch(
        "homeassistant.helpers.entity.Entity.entity_registry_enabled_default",
        new_callable=PropertyMock,
        return_value=True,
    ):
        yield


@pytest.fixture(autouse=True)
def no_deprecated_calls(caplog: pytest.LogCaptureFixture) -> Iterator[None]:
    """Fail a test in which Home Assistant reports this integration for a deprecated call."""
    yield
    reports = [
        record.getMessage()
        for phase in ("setup", "call")
        for record in caplog.get_records(phase)
        if record.name == "homeassistant.helpers.frame"
        and f"custom integration '{DOMAIN}'" in record.getMessage()
    ]
    assert not reports, reports
