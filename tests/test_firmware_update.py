"""Tests for the firmware update coordinator and entity."""

from importlib import import_module
from types import SimpleNamespace

import pytest

from ha_stubs import UpdateFailed, ConfigEntryAuthFailed


class _Wallbox:
    """Fake REST API for firmware updates."""

    def __init__(self, update_response=None, installed_response=None, fail_auth=False):
        self.update_response = update_response
        self.installed_response = installed_response
        self.fail_auth = fail_auth
        self.requests = []

    def session_factory(self, **_kwargs):
        return _HttpSession(self)


class _HttpResponse:
    """Async context manager response for aiohttp get/post."""

    def __init__(self, wallbox, url, headers=None, params=None, is_post=False):
        self._wallbox = wallbox
        self._url = url
        self._headers = headers
        self._params = params
        self._wallbox.requests.append({
            "url": url, "headers": headers, "params": params, "is_post": is_post
        })
        if wallbox.fail_auth and url.endswith("/AuthManagement/login"):
            self.status = 401
        else:
            self.status = 200

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def raise_for_status(self):
        pass

    async def text(self):
        if self._url.endswith("/Nonce"):
            return '"abc123"'
        return "{}"

    async def json(self):
        import json
        if self._url.endswith("/Nonce"):
            return "abc123"
        if self._url.endswith("/AuthManagement/login"):
            if self._wallbox.fail_auth:
                return None
            return {"token": "test_token"}
        if self._url.endswith("/Update/check"):
            return json.loads(self._wallbox.update_response)
        if self._url.endswith("/Update"):
            return json.loads(self._wallbox.installed_response)
        return {}


class _HttpSession:
    def __init__(self, wallbox):
        self._wallbox = wallbox

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def get(self, url, headers=None, params=None):
        return _HttpResponse(self._wallbox, url, headers, params, is_post=False)

    def post(self, url, headers=None, json=None):
        return _HttpResponse(self._wallbox, url, headers, json, is_post=True)


@pytest.fixture
def wallbox():
    return _Wallbox(
        update_response='{"update": {"version": "1.6.49", "releaseDate": "2026-11-30", "isCritical": false, "isFullUpdate": true, "abstract": "New release", "compatibleArticles": ["1347111205.*"], "extendedChangeLog": [{"header": "New Features", "bullets": [{"label": "", "description": "TOR compliance"}]}]}}',
        installed_response='{"lastCheckTimestamp": "2026-12-16T20:40:21.95Z", "automaticUpdate": "None", "versions": [{"name": "ComBoard", "software": "1.6.48", "releaseDate": "2026-10-12T12:00:00Z"}, {"name": "HMI", "software": "1.2.1", "releaseDate": "-"}, {"name": "Basisboard", "software": "2023.21.11497-...", "releaseDate": "-"}]}'
    )


@pytest.fixture
def wallbox_no_update():
    return _Wallbox(
        update_response='{}',
        installed_response='{"lastCheckTimestamp": "2026-12-16T20:40:21.95Z", "automaticUpdate": "None", "versions": [{"name": "ComBoard", "software": "1.6.48", "releaseDate": "2026-10-12T12:00:00Z"}]}'
    )


@pytest.fixture
def wallbox_incompatible():
    return _Wallbox(
        update_response='{"update": {"version": "1.6.49", "releaseDate": "2026-11-30", "isCritical": false, "compatibleArticles": ["9999999999.*"]}}',
        installed_response='{"lastCheckTimestamp": "2026-12-16T20:40:21.95Z", "automaticUpdate": "None", "versions": [{"name": "ComBoard", "software": "1.6.48"}]}'
    )


@pytest.fixture
def wallbox_auth_fail():
    return _Wallbox(fail_auth=True)


def _make_coordinator(integration, wallbox, monkeypatch, article_number="1347111205"):
    module = import_module(f"{integration.__name__}.coordinator")
    monkeypatch.setattr(module.aiohttp, "ClientSession", wallbox.session_factory)
    hass = SimpleNamespace(config=SimpleNamespace(currency="EUR"))
    coordinator = module.FirmwareUpdateCoordinator(hass, "192.0.2.10", 80, "pw", article_number)
    coordinator.async_set_updated_data = lambda data: None
    return coordinator


def _update(coordinator):
    import asyncio
    return asyncio.run(coordinator._async_update_data())


def test_update_available(wallbox, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox, monkeypatch)
    data = _update(coordinator)

    assert data["installed"] == "1.6.48"
    assert data["latest"] == "1.6.49"
    assert data["is_critical"] is False
    assert data["update_available"] is True
    assert data["release_date"] == "2026-11-30T00:00:00Z"
    assert "TOR compliance" in data["summary"]
    assert data["hmi_version"] == "1.2.1"
    assert data["baseboard_version"] == "2023.21.11497-..."


def test_no_update_available(wallbox_no_update, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox_no_update, monkeypatch)
    data = _update(coordinator)

    assert data["installed"] == "1.6.48"
    assert data["latest"] == "1.6.48"
    assert data["update_available"] is False


def test_incompatible_article_number(wallbox_incompatible, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox_incompatible, monkeypatch, article_number="1111111111")
    data = _update(coordinator)

    assert data["update_available"] is False


def test_auth_failure(wallbox_auth_fail, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox_auth_fail, monkeypatch)
    with pytest.raises(ConfigEntryAuthFailed):
        _update(coordinator)


def test_summary_truncation(wallbox, integration, monkeypatch):
    import json
    long_abstract = "A" * 200
    long_changelog = [{"header": "Features", "bullets": [{"label": "", "description": "B" * 100}]}]
    wallbox.update_response = json.dumps({
        "update": {
            "version": "1.6.49",
            "releaseDate": "2026-11-30",
            "isCritical": False,
            "compatibleArticles": ["1347111205.*"],
            "abstract": long_abstract,
            "extendedChangeLog": long_changelog
        }
    })
    coordinator = _make_coordinator(integration, wallbox, monkeypatch)
    data = _update(coordinator)
    assert len(data["summary"]) <= 255


def test_release_date_format(wallbox, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox, monkeypatch)
    data = _update(coordinator)
    assert data["release_date"] == "2026-11-30T00:00:00Z"


def test_critical_update(wallbox, integration, monkeypatch):
    wallbox.update_response = '{"update": {"version": "1.6.49", "releaseDate": "2026-11-30", "isCritical": true, "compatibleArticles": ["1347111205.*"], "abstract": "Security fix"}}'
    coordinator = _make_coordinator(integration, wallbox, monkeypatch)
    data = _update(coordinator)
    assert data["is_critical"] is True


def test_incompatible_latest_equals_installed(wallbox_incompatible, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox_incompatible, monkeypatch, article_number="1111111111")
    data = _update(coordinator)
    assert data["latest"] == data["installed"]
    assert data["summary"] == ""
    assert data["is_critical"] is False


def test_last_check_from_update_endpoint(wallbox, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox, monkeypatch)
    data = _update(coordinator)
    assert data["last_check"] == "2026-12-16T20:40:21.95Z"


def test_automatic_update_from_update_endpoint(wallbox, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox, monkeypatch)
    data = _update(coordinator)
    assert data["automatic_update"] == "None"


def test_no_install_endpoints_called(wallbox, integration, monkeypatch):
    coordinator = _make_coordinator(integration, wallbox, monkeypatch)
    _update(coordinator)
    requests = wallbox.requests
    install_endpoints = [r for r in requests if any(ep in r["url"] for ep in ["/Update/install", "/Update/upload", "/Update/configuration"])]
    post_requests = [r for r in requests if r["is_post"]]
    assert len(install_endpoints) == 0
    assert len(post_requests) == 1
    assert "/AuthManagement/login" in post_requests[0]["url"]


def test_entity_unique_id_and_device_info(integration, monkeypatch):
    module = import_module(f"{integration.__name__}.update")
    entry = SimpleNamespace(entry_id="abc", data={"host": "192.0.2.10"})
    public_info = {
        "articleName": "AMTRON 4Business 730",
        "currentVersion": "1.6.48",
        "serialNumber": "SN12345"
    }
    fake_coordinator = SimpleNamespace(data={
        "installed": "1.6.48",
        "latest": "1.6.49",
        "summary": "Test update",
        "release_date": "2026-11-30T00:00:00Z"
    })
    entity = module.FirmwareUpdateEntity(fake_coordinator, public_info, entry)
    assert entity._attr_unique_id == "abc_firmware"
    assert entity._attr_device_info is not None
    assert entity._attr_device_info["identifiers"] == {("mennekes_amtron", "abc")}
    assert entity.installed_version == "1.6.48"
    assert entity.latest_version == "1.6.49"


def test_firmware_coordinator_has_no_interval(integration, monkeypatch):
    module = import_module(f"{integration.__name__}.coordinator")
    hass = SimpleNamespace(config=SimpleNamespace(currency="EUR"))
    coordinator = module.FirmwareUpdateCoordinator(hass, "192.0.2.10", 80, "pw", "1347111205")
    assert coordinator.update_interval is None
