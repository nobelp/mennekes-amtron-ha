"""The whole charging history must be read, not only the first page (issue #16)."""

import asyncio
from importlib import import_module

import pytest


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


class _FakeSession:
    """Serves a history of `total` sessions page-wise, honouring skip/take."""

    def __init__(self, total, *, with_count):
        self._history = [
            {"startTime": f"2026-01-01T00:{i // 60:02d}:{i % 60:02d}", "id": i}
            for i in range(total)
        ]
        self._with_count = with_count
        self.calls = []

    def get(self, url, headers=None, params=None):
        self.calls.append(params)
        skip, take = params["skip"], params["take"]
        page = self._history[skip : skip + take]
        body = {"list": page}
        if self._with_count:
            body["count"] = len(self._history)
        return _Response(body)


@pytest.fixture
def coordinator(integration):
    cls = import_module(f"{integration.__name__}.coordinator").SessionDataCoordinator
    instance = cls.__new__(cls)
    instance._base_url = "http://wallbox.invalid"
    return instance


@pytest.mark.parametrize("with_count", [True, False])
@pytest.mark.parametrize("total", [0, 99, 100, 101, 250])
def test_all_sessions_are_fetched(coordinator, total, with_count):
    session = _FakeSession(total, with_count=with_count)

    fetched = asyncio.run(coordinator._fetch_sessions(session, "token"))

    assert len(fetched) == total
    assert len({s["id"] for s in fetched}) == total


def test_paging_stops_at_reported_total(coordinator):
    session = _FakeSession(200, with_count=True)

    asyncio.run(coordinator._fetch_sessions(session, "token"))

    assert [c["skip"] for c in session.calls] == [0, 100]
