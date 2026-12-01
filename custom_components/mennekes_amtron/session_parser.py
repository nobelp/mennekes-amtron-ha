"""Parsing of the wallbox charging transaction history.

Older firmware and firmware 1.6.46 return different field names and container
keys for the same data (see issue #10). The lookups below try the known names
in order, so both shapes work. This module has no Home Assistant imports and
can be tested on its own.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

# Container keys that hold the session list, in order of preference.
_CONTAINER_KEYS = ("items", "data", "list")
# Field names per value, in order of preference. The first non-empty value wins.
_START_KEYS = ("startTime", "startTimestamp")
_END_KEYS = ("endTime", "stopTime", "stopTimestamp")
_ENERGY_KEYS = ("energyConsumption", "energy_kwh", "chargedEnergy")
_RFID_KEYS = ("rfidTag", "rfid")
# An incremental read starts this long before the newest known session, so a
# session that was still running at the last read is fetched again and completed.
_RESYNC_OVERLAP = timedelta(days=1)
_TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%S.000Z"


def extract_sessions(body: Any) -> list[dict[str, Any]]:
    """Return the session list from a response body, whichever container it uses."""
    if isinstance(body, list):
        return body
    if not isinstance(body, dict):
        return []
    for key in _CONTAINER_KEYS:
        value = body.get(key)
        if isinstance(value, list):
            return value
    return []


def _first_value(raw: dict[str, Any], keys: tuple[str, ...]) -> Any:
    """Return the first value that is set and not empty. A value of 0 counts as set."""
    for key in keys:
        value = raw.get(key)
        if value is not None and value != "":
            return value
    return None


def _rfid_of(raw: dict[str, Any]) -> str:
    rfid = _first_value(raw, _RFID_KEYS)
    if rfid is None:
        # Firmware 1.6.46 nests the tag; the value can be null.
        user_token = raw.get("userToken") or {}
        rfid = user_token.get("identifier") if isinstance(user_token, dict) else None
    return str(rfid or "")


def parse_session(raw: dict[str, Any]) -> dict[str, Any]:
    """Map one wallbox session to the fields the integration uses.

    Timestamps are kept as the wallbox sends them (ISO 8601 strings), so they
    can be sorted as text. Energy is in kWh.
    """
    return {
        "rfid": _rfid_of(raw),
        "energy_kwh": float(_first_value(raw, _ENERGY_KEYS) or 0),
        "start": str(_first_value(raw, _START_KEYS) or ""),
        "end": str(_first_value(raw, _END_KEYS) or ""),
    }


def parse_sessions(raw_sessions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Parse all sessions, newest first.

    The wallbox can return the oldest session first, so the order is set here
    and not taken from the response.
    """
    sessions = [parse_session(raw) for raw in raw_sessions]
    return sorted(sessions, key=lambda session: session["start"], reverse=True)


def session_key(raw: dict[str, Any]) -> str:
    """Identify a session across reads: its start time and RFID tag.

    Not an id of the firmware: the stored sessions only keep the fields below,
    and a fetched session must get the same key as its stored copy.
    """
    return f"{_first_value(raw, _START_KEYS) or ''}|{_rfid_of(raw)}"


def slim_session(raw: dict[str, Any]) -> dict[str, Any]:
    """Reduce a wallbox session to the fields the integration uses (data minimisation).

    The wallbox sends far more: names of the tag holder, the user token, signed
    meter values, OCPP and cloud status. None of it is needed, so none is stored.
    The result uses field names that parse_session understands, and slimming an
    already slim session returns it unchanged.
    """
    parsed = parse_session(raw)
    return {
        "startTime": parsed["start"],
        "stopTime": parsed["end"],
        "energyConsumption": parsed["energy_kwh"],
        "rfidTag": parsed["rfid"],
    }


def merge_sessions(
    stored: list[dict[str, Any]], fetched: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Add fetched sessions to the stored ones; a fetched session replaces its stored copy.

    Replacing matters for a session that was still running when it was stored.
    """
    merged = {session_key(raw): raw for raw in stored}
    merged.update({session_key(raw): raw for raw in fetched})
    return list(merged.values())


def incremental_start(raw_sessions: list[dict[str, Any]]) -> str | None:
    """Start of the time window for fetching only new sessions, or None for a full read.

    None when nothing is known yet or a timestamp cannot be read, because then
    a full read is the only safe choice.
    """
    newest: datetime | None = None
    for raw in raw_sessions:
        text = _first_value(raw, _START_KEYS)
        try:
            started = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
        except ValueError:
            return None
        if started.tzinfo is None:
            started = started.replace(tzinfo=timezone.utc)
        if newest is None or started > newest:
            newest = started
    if newest is None:
        return None
    return (newest.astimezone(timezone.utc) - _RESYNC_OVERLAP).strftime(_TIMESTAMP_FORMAT)
