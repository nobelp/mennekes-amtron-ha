"""Pure functions behind the stored charging history (issue #17)."""

from session_parser import incremental_start, merge_sessions, session_key


def test_key_uses_the_id_when_the_firmware_sends_one():
    assert session_key({"id": 7, "startTime": "x"}) == session_key({"id": 7, "startTime": "y"})


def test_key_without_id_is_start_plus_tag():
    one = {"startTime": "2026-11-01T10:00:00Z", "rfidTag": "A"}
    other = {"startTime": "2026-11-01T10:00:00Z", "rfidTag": "B"}
    assert session_key(one) != session_key(other)


def test_merge_replaces_the_stored_copy_with_the_fetched_one():
    stored = [{"id": 1, "energyConsumption": 1}]
    fetched = [{"id": 1, "energyConsumption": 5}, {"id": 2, "energyConsumption": 2}]

    merged = merge_sessions(stored, fetched)

    assert merged == [{"id": 1, "energyConsumption": 5}, {"id": 2, "energyConsumption": 2}]


def test_incremental_start_is_one_day_before_the_newest_session():
    sessions = [
        {"startTime": "2026-11-03T08:30:00Z"},
        {"startTime": "2026-11-05T09:15:00+01:00"},
    ]
    assert incremental_start(sessions) == "2026-11-04T08:15:00.000Z"


def test_incremental_start_without_sessions_is_a_full_read():
    assert incremental_start([]) is None


def test_incremental_start_with_unreadable_timestamp_is_a_full_read():
    assert incremental_start([{"startTime": "not a date"}]) is None
    assert incremental_start([{}]) is None
