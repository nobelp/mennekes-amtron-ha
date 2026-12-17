"""System events keep the last state when the wallbox times out (issue #18)."""

import asyncio
from datetime import datetime
from importlib import import_module
from types import SimpleNamespace

import pytest
from ha_stubs import ConfigEntryAuthFailed, UpdateFailed

EVENTS = {
    "events": [
        {"time": "2026-12-17T10:00:00Z", "level": "Info", "event_id": "1", "description": "a"},
        {"time": "2026-12-17T11:00:00Z", "level": "Info", "event_id": "2", "description": "b"},
    ],
    "fetched": 2,
    "levels": ["Info"],
    "event_ids": ["1", "2"],
    "total": 2,
}


class _Session:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


@pytest.fixture
def module(integration, monkeypatch):
    module = import_module(f"{integration.__name__}.coordinator")
    monkeypatch.setattr(module.aiohttp, "ClientSession", lambda **_kwargs: _Session())
    return module


@pytest.fixture
def wallbox(module, monkeypatch):
    state = SimpleNamespace(login_error=None, fetch_error=None)

    async def fake_authenticate(*_args):
        if state.login_error:
            raise state.login_error
        return "token"

    monkeypatch.setattr(module, "authenticate_installer", fake_authenticate)
    return state


@pytest.fixture
def coordinator(module, wallbox):
    coordinator = module.SystemEventsCoordinator(SimpleNamespace(), "192.0.2.10", 80, "pw")

    async def fake_fetch(_session, _token):
        if wallbox.fetch_error:
            raise wallbox.fetch_error
        return {**EVENTS, "events": list(EVENTS["events"])}

    coordinator._fetch_events = fake_fetch
    return coordinator


def update(coordinator):
    return asyncio.run(coordinator._async_update_data())


def test_failed_read_keeps_last_events(coordinator, wallbox):
    first = update(coordinator)
    wallbox.fetch_error = asyncio.TimeoutError()

    second = update(coordinator)

    assert second["events"] == first["events"]
    assert len(second["events"]) == 2
    assert second["stale"] is True
    assert second["last_success"] == first["last_success"]


def test_failed_read_without_previous_events_is_update_failure(coordinator, wallbox):
    wallbox.fetch_error = asyncio.TimeoutError()

    with pytest.raises(UpdateFailed):
        update(coordinator)


def test_successful_read_sets_last_success_and_not_stale(coordinator):
    data = update(coordinator)

    assert data["stale"] is False
    assert datetime.fromisoformat(data["last_success"]).tzinfo is not None


def test_wrong_password_still_raises_auth_failed(coordinator, module, wallbox):
    update(coordinator)
    wallbox.login_error = module.InvalidCredentials("401")

    with pytest.raises(ConfigEntryAuthFailed):
        update(coordinator)
