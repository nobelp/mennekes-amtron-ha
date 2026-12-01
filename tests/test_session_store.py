"""The charging history is stored and read incrementally (issue #17)."""

import asyncio
from importlib import import_module
from types import SimpleNamespace

import pytest
from ha_stubs import FakeStore, UpdateFailed


def _session(number: int, *, rfid: str = "TAG", end: str = "done") -> dict:
    """The n-th session, one per hour on 2026-11-01, so start times sort by number."""
    return {
        "startTime": f"2026-11-{1 + number // 24:02d}T{number % 24:02d}:00:00Z",
        "stopTime": end,
        "rfidTag": rfid,
        "energyConsumption": 10,
    }


class _Wallbox:
    """Fake REST API: serves the history, honours from/skip/take, can fail."""

    def __init__(self, history):
        self.history = history
        self.fail = None
        self.requests = []

    def session_factory(self, **_kwargs):
        return _HttpSession(self)


class _HttpSession:
    def __init__(self, wallbox):
        self._wallbox = wallbox

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def get(self, url, headers=None, params=None):
        self._wallbox.requests.append(params)
        if self._wallbox.fail:
            raise self._wallbox.fail
        newer = [s for s in self._wallbox.history if s["startTime"] >= params["from"]]
        page = newer[params["skip"] : params["skip"] + params["take"]]
        return _Response({"list": page, "count": len(newer)})


class _Response:
    def __init__(self, body):
        self._body = body

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def raise_for_status(self):
        pass

    async def json(self):
        return self._body


@pytest.fixture
def wallbox():
    return _Wallbox([_session(n) for n in range(5)])


@pytest.fixture
def make_coordinator(integration, wallbox, monkeypatch):
    module = import_module(f"{integration.__name__}.coordinator")
    monkeypatch.setattr(module.aiohttp, "ClientSession", wallbox.session_factory)

    async def fake_authenticate(*_args):
        return "token"

    monkeypatch.setattr(module, "authenticate_installer", fake_authenticate)

    def build():
        hass = SimpleNamespace(config=SimpleNamespace(currency="EUR"))
        coordinator = module.SessionDataCoordinator(hass, "192.0.2.10", 80, "pw", 0.3, "entry-1")
        coordinator.published = []
        coordinator.async_set_updated_data = coordinator.published.append
        return coordinator

    return build


def update(coordinator):
    return asyncio.run(coordinator._async_update_data())


def test_first_read_stores_all_sessions(make_coordinator):
    coordinator = make_coordinator()

    data = update(coordinator)

    assert data["total_sessions"] == 5
    assert len(FakeStore.files["mennekes_amtron.sessions_entry-1"]["sessions"]) == 5


def test_later_read_asks_only_for_the_window_after_the_newest_stored_session(
    make_coordinator, wallbox
):
    coordinator = make_coordinator()
    update(coordinator)
    wallbox.history.append(_session(5))
    wallbox.requests.clear()

    data = update(coordinator)

    assert data["total_sessions"] == 6
    # Newest stored session starts 2026-11-01T04:00; the window opens one day earlier.
    assert wallbox.requests[0]["from"] == "2026-10-31T04:00:00.000Z"


def test_overlap_does_not_duplicate_sessions(make_coordinator):
    coordinator = make_coordinator()
    update(coordinator)

    assert update(coordinator)["total_sessions"] == 5


def test_session_that_was_still_running_is_completed_by_the_next_read(
    make_coordinator, wallbox
):
    wallbox.history = [_session(0, end="")]
    coordinator = make_coordinator()
    update(coordinator)
    wallbox.history = [_session(0, end="2026-11-01T01:00:00Z")]

    data = update(coordinator)

    assert data["total_sessions"] == 1
    assert data["sessions"][0]["end"] == "2026-11-01T01:00:00Z"


def test_stored_sessions_are_shown_after_a_restart_without_the_wallbox(
    make_coordinator, wallbox
):
    update(make_coordinator())
    wallbox.requests.clear()

    restarted = make_coordinator()
    asyncio.run(restarted.async_load_stored())

    assert restarted.published[0]["total_sessions"] == 5
    assert wallbox.requests == []


def test_failed_read_keeps_the_stored_sessions(make_coordinator, wallbox):
    coordinator = make_coordinator()
    update(coordinator)
    wallbox.fail = TimeoutError()  # str() is empty, as in the real log

    data = update(coordinator)

    assert data["total_sessions"] == 5


def test_failed_read_without_stored_sessions_is_an_update_failure(make_coordinator, wallbox):
    wallbox.fail = TimeoutError()

    with pytest.raises(UpdateFailed):
        update(make_coordinator())


def test_full_read_merges_and_keeps_sessions_the_wallbox_no_longer_lists(
    make_coordinator, wallbox
):
    coordinator = make_coordinator()
    update(coordinator)
    wallbox.history = wallbox.history[2:]  # the wallbox dropped its two oldest sessions
    wallbox.requests.clear()
    coordinator._read_full_history = True

    data = update(coordinator)

    assert wallbox.requests[0]["from"] == "2024-01-01T00:00:00.000Z"
    assert data["total_sessions"] == 5


def test_wallbox_that_ignores_skip_does_not_cause_endless_paging(make_coordinator, wallbox):
    wallbox.history = [_session(n) for n in range(150)]
    original_get = _HttpSession.get

    def ignore_skip(self, url, headers=None, params=None):
        return original_get(self, url, headers, {**params, "skip": 0})

    _HttpSession.get = ignore_skip
    try:
        data = update(make_coordinator())
    finally:
        _HttpSession.get = original_get

    assert data["total_sessions"] == 100
    assert len(wallbox.requests) == 2


def test_stored_sessions_contain_only_the_minimal_fields(make_coordinator, wallbox):
    wallbox.history = [
        {**_session(0), "whitelistEntryFirstName": "Erika", "userToken": {"identifier": "X"}}
    ]

    update(make_coordinator())

    stored = FakeStore.files["mennekes_amtron.sessions_entry-1"]["sessions"]
    assert set(stored[0]) == {"startTime", "stopTime", "energyConsumption", "rfidTag"}


def test_file_of_beta_1_is_rewritten_without_personal_data(make_coordinator):
    fat = {**_session(0), "whitelistEntryFirstName": "Erika", "userToken": {"identifier": "X"}}
    FakeStore.files["mennekes_amtron.sessions_entry-1"] = {"sessions": [fat]}
    coordinator = make_coordinator()

    asyncio.run(coordinator.async_load_stored())

    stored = FakeStore.files["mennekes_amtron.sessions_entry-1"]["sessions"]
    assert stored == [
        {"startTime": fat["startTime"], "stopTime": "done", "energyConsumption": 10.0, "rfidTag": "TAG"}
    ]
    assert coordinator.published[0]["total_sessions"] == 1


def test_stored_slim_sessions_are_not_rewritten_on_load(make_coordinator):
    update(make_coordinator())
    before = FakeStore.files["mennekes_amtron.sessions_entry-1"]
    FakeStore.files["mennekes_amtron.sessions_entry-1"] = None  # a rewrite would restore it

    asyncio.run(make_coordinator().async_load_stored())

    assert FakeStore.files["mennekes_amtron.sessions_entry-1"] is None
    assert before["sessions"]
