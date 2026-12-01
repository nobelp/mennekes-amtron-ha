"""Pure functions behind the stored charging history (issue #17)."""

from session_parser import incremental_start, merge_sessions, session_key, slim_session


def test_key_ignores_ids_so_a_fetched_session_matches_its_slim_stored_copy():
    fetched = {"id": 7, "startTimestamp": "2026-11-01T10:00:00Z", "rfidTag": "A"}

    assert session_key(fetched) == session_key(slim_session(fetched))


def test_key_is_start_plus_tag():
    one = {"startTime": "2026-11-01T10:00:00Z", "rfidTag": "A"}
    other = {"startTime": "2026-11-01T10:00:00Z", "rfidTag": "B"}
    assert session_key(one) != session_key(other)


def test_merge_replaces_the_stored_copy_with_the_fetched_one():
    stored = [{"startTime": "2026-11-01T10:00:00Z", "rfidTag": "A", "energyConsumption": 1}]
    fetched = [
        {"startTime": "2026-11-01T10:00:00Z", "rfidTag": "A", "energyConsumption": 5},
        {"startTime": "2026-11-02T10:00:00Z", "rfidTag": "A", "energyConsumption": 2},
    ]

    merged = merge_sessions(stored, fetched)

    assert [m["energyConsumption"] for m in merged] == [5, 2]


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


# A session as firmware 1.6.46 sends it, with invented example values.
_FIRMWARE_RECORD = {
    "startTimestamp": "2026-11-01T10:00:00Z",
    "stopTimestamp": "2026-11-01T12:30:00Z",
    "chargedEnergy": 12.5,
    "userToken": {"identifier": "04AABBCCDD"},
    "whitelistEntryFirstName": "Erika",
    "whitelistEntrySecondName": "Muster",
    "signedStartMeterValue": "signature",
    "ocppTransactionId": 4711,
}


def test_slim_session_keeps_only_what_the_integration_uses():
    assert slim_session(_FIRMWARE_RECORD) == {
        "startTime": "2026-11-01T10:00:00Z",
        "stopTime": "2026-11-01T12:30:00Z",
        "energyConsumption": 12.5,
        "rfidTag": "04AABBCCDD",
    }


def test_slim_session_stores_no_personal_data():
    stored = str(slim_session(_FIRMWARE_RECORD))

    assert "Erika" not in stored and "Muster" not in stored and "signature" not in stored


def test_slimming_twice_changes_nothing():
    once = slim_session(_FIRMWARE_RECORD)

    assert slim_session(once) == once


def test_slim_session_of_a_running_session_has_no_end():
    running = {**_FIRMWARE_RECORD, "stopTimestamp": None}

    assert slim_session(running)["stopTime"] == ""
