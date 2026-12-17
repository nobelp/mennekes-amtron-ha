from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    API_EVENT_LIMIT,
    DOMAIN,
    METER_BLOCK_COUNT,
    MODBUS_CONNECT_TIMEOUT,
    MODBUS_SLAVE_ID,
    REG_CP_STATUS,
    REG_ENERGY_L1,
    REG_HEMS_CURRENT_LIMIT,
    REG_MAX_CURRENT_EV,
    REG_PHASE_SWITCH_MODE,
    REG_SAFE_CURRENT,
    REG_SESSION_ENERGY,
    REG_SIGNALED_CURRENT,
    REG_VEHICLE_STATE,
    SESSION_HISTORY_START,
    SESSION_MAX_PAGES,
    SESSION_PAGE_SIZE,
    SESSION_STORAGE_KEY,
    SESSION_STORAGE_VERSION,
)
from .session_parser import (
    extract_sessions,
    incremental_start,
    merge_sessions,
    parse_sessions,
    session_key,
    slim_session,
)

_LOGGER = logging.getLogger(__name__)


class InvalidCredentials(Exception):
    """The wallbox rejected the installer password."""


async def authenticate_installer(
    session: aiohttp.ClientSession, base_url: str, password: str
) -> str:
    """Fetch a single-use nonce and exchange the installer password for a token.

    Used by the config flow (to validate the password) and by the REST coordinators.
    Raises InvalidCredentials if the wallbox rejects the password.
    """
    async with session.get(f"{base_url}/Nonce") as r:
        r.raise_for_status()
        nonce = (await r.text()).strip().strip('"')

    async with session.post(
        f"{base_url}/AuthManagement/login",
        headers={"X-Nonce": nonce, "Content-Type": "application/json"},
        json={"username": "Installer", "password": password},
    ) as r:
        if r.status in (401, 403):
            raise InvalidCredentials(f"Wallbox rejected the login with HTTP {r.status}")
        r.raise_for_status()
        payload = await r.json()
        token = payload.get("token") or payload.get("access_token", "")
        if not token:
            raise UpdateFailed("Authentication returned no token")
        return token


def _to_uint32(high: int, low: int) -> int:
    """Combine two registers into an unsigned 32-bit value, high word first."""
    return (high << 16) | low


def _to_int32(high: int, low: int) -> int:
    """Combine two registers into a signed 32-bit value, high word first."""
    val = (high << 16) | low
    return val - 4294967296 if val > 2147483647 else val


class ModbusDataCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, host: str, port: int, scan_interval: int) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_modbus",
            update_interval=timedelta(seconds=scan_interval),
        )
        self._host = host
        self._port = port
        self._client = None

    def _discard_client(self) -> None:
        """Close the current client, if any, so that it holds no connection."""
        if self._client is not None:
            self._client.close()
            self._client = None

    async def _get_client(self):
        from pymodbus.client import AsyncModbusTcpClient

        if self._client is not None and self._client.connected:
            return self._client

        # Close the stale client before replacing it. pymodbus' own auto-reconnect
        # is disabled (reconnect_delay=0): the coordinator already reconnects on
        # every update, and an abandoned client would otherwise keep reconnecting
        # in the background, piling up sessions on a wallbox that serves one
        # Modbus client at a time (issue #13).
        self._discard_client()

        self._client = AsyncModbusTcpClient(
            self._host,
            port=self._port,
            timeout=MODBUS_CONNECT_TIMEOUT,
            reconnect_delay=0,
        )
        await self._client.connect()

        # connect() can report success while the wallbox drops the session again
        # right after the TCP handshake, so the transport state is the only
        # reliable signal. Without this check the first read would fail with a
        # bare pymodbus ConnectionException traceback instead of a usable hint.
        if not self._client.connected:
            self._discard_client()
            raise UpdateFailed(
                f"No Modbus TCP connection to {self._host}:{self._port} — the wallbox "
                "accepted the TCP handshake and closed it again. It serves a single "
                "Modbus client at a time, so check for a second Home Assistant instance, "
                "a YAML 'modbus:' block polling the same wallbox, or an external energy "
                "manager holding the connection. Verify Modbus TCP is enabled as well."
            )

        return self._client

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            client = await self._get_client()
            data: dict[str, Any] = {}

            # OCPP status (104) + error codes (105–112, 4 * uint32)
            r = await client.read_holding_registers(REG_CP_STATUS, count=9, device_id=MODBUS_SLAVE_ID)
            if not r.isError() and len(r.registers) >= 9:
                regs = r.registers
                data["cp_status"] = regs[0]
                data["error_codes"] = [
                    _to_uint32(regs[i], regs[i + 1]) for i in range(1, 9, 2)
                ]

            # Vehicle state (122) and CP availability (124) must be read
            # separately: register 123 is not readable and answers with
            # Modbus exception 0x02 (Illegal Data Address), so any block read
            # spanning 122–124 fails and leaves both values unset.
            r = await client.read_holding_registers(REG_VEHICLE_STATE, count=1, device_id=MODBUS_SLAVE_ID)
            if not r.isError():
                data["vehicle_state"] = r.registers[0]
            r = await client.read_holding_registers(REG_VEHICLE_STATE + 2, count=1, device_id=MODBUS_SLAVE_ID)
            if not r.isError():
                data["cp_availability"] = r.registers[0]

            # Safe current + comm timeout: 131–132 (2 registers)
            r = await client.read_holding_registers(REG_SAFE_CURRENT, count=2, device_id=MODBUS_SLAVE_ID)
            if not r.isError():
                data["safe_current"] = r.registers[0]
                data["comm_timeout"] = r.registers[1]

            # Meter block 200–227. Every value is an int32 spread over two
            # registers, high word first. Reading only the high word (as an
            # earlier revision did) yields 0 for realistic power and voltage
            # readings, because those fit entirely into the low word.
            r = await client.read_holding_registers(
                REG_ENERGY_L1, count=METER_BLOCK_COUNT, device_id=MODBUS_SLAVE_ID
            )
            if not r.isError() and len(r.registers) >= METER_BLOCK_COUNT:
                regs = r.registers
                # Energy 200–205 [Wh] → kWh. L1 carries the meter total,
                # L2/L3 report 0 on this device family.
                data["energy_l1"] = round(_to_int32(regs[0], regs[1]) / 1000.0, 3)
                data["energy_l2"] = round(_to_int32(regs[2], regs[3]) / 1000.0, 3)
                data["energy_l3"] = round(_to_int32(regs[4], regs[5]) / 1000.0, 3)
                # Power 206–211 [W]
                data["power_l1"] = _to_int32(regs[6], regs[7])
                data["power_l2"] = _to_int32(regs[8], regs[9])
                data["power_l3"] = _to_int32(regs[10], regs[11])
                # Current 212–217 [mA] → A
                data["current_l1"] = round(_to_int32(regs[12], regs[13]) / 1000.0, 3)
                data["current_l2"] = round(_to_int32(regs[14], regs[15]) / 1000.0, 3)
                data["current_l3"] = round(_to_int32(regs[16], regs[17]) / 1000.0, 3)
                # Total energy 218–219 [Wh] → kWh
                data["total_energy"] = round(_to_int32(regs[18], regs[19]) / 1000.0, 3)
                # Total power 220–221 [W]
                data["total_power"] = _to_int32(regs[20], regs[21])
                # Voltage 222–227 [V]
                data["voltage_l1"] = _to_int32(regs[22], regs[23])
                data["voltage_l2"] = _to_int32(regs[24], regs[25])
                data["voltage_l3"] = _to_int32(regs[26], regs[27])

            # Signaled current: 706 (1 register)
            r = await client.read_holding_registers(REG_SIGNALED_CURRENT, count=1, device_id=MODBUS_SLAVE_ID)
            if not r.isError():
                data["signaled_current"] = r.registers[0]

            # Max current EV: 715 (1 register)
            r = await client.read_holding_registers(REG_MAX_CURRENT_EV, count=1, device_id=MODBUS_SLAVE_ID)
            if not r.isError():
                data["max_current_ev"] = r.registers[0]

            # Session data: 716-719 (2 x uint32)
            r = await client.read_holding_registers(REG_SESSION_ENERGY, count=4, device_id=MODBUS_SLAVE_ID)
            if not r.isError() and len(r.registers) >= 4:
                regs = r.registers
                # Charged Energy: 716-717 [Wh] → kWh
                data["session_energy"] = round(_to_uint32(regs[0], regs[1]) / 1000.0, 3)
                # Charging Duration: 718-719 [s]
                data["session_duration"] = _to_uint32(regs[2], regs[3])

            # HEMS limit (v1.5): 2000 (1 register)
            r = await client.read_holding_registers(REG_HEMS_CURRENT_LIMIT, count=1, device_id=MODBUS_SLAVE_ID)
            if not r.isError():
                data["hems_current_limit"] = r.registers[0]

            # Phase Switch Mode: 2020 (1 register)
            r = await client.read_holding_registers(REG_PHASE_SWITCH_MODE, count=1, device_id=MODBUS_SLAVE_ID)
            if not r.isError():
                data["phase_switch_mode"] = r.registers[0]

            return data

        except UpdateFailed:
            raise
        except Exception as err:
            self._discard_client()
            raise UpdateFailed(f"Modbus communication error: {err}") from err

    async def write_register(self, address: int, value: int) -> bool:
        try:
            client = await self._get_client()
            result = await client.write_register(address, value, device_id=MODBUS_SLAVE_ID)
            return not result.isError()
        except Exception as err:
            _LOGGER.error("Failed to write register %s = %s: %s", address, value, err)
            self._discard_client()
            return False

    async def async_close(self) -> None:
        self._discard_client()


class WallboxApiCoordinator(DataUpdateCoordinator):
    """Base for the REST API coordinators.

    Both REST coordinators refresh on demand only — the wallbox accepts a single
    Modbus client and every REST call costs a full nonce/login round trip, so
    polling them on a timer buys nothing. Home Assistant fetches once during
    setup, afterwards the refresh buttons trigger an update.
    """

    def __init__(self, hass: HomeAssistant, name: str, host: str, api_port: int,
                 password: str) -> None:
        super().__init__(hass, _LOGGER, name=name, update_interval=None)
        self._host = host
        self._password = password
        self._base_url = f"http://{host}:{api_port}/api/v1"


class SessionDataCoordinator(WallboxApiCoordinator):
    """Charging history, kept in Home Assistant storage (issue #17).

    The wallbox web server is slow and often times out, so the sessions read so
    far are stored and survive restarts and failed reads. A refresh only asks
    for sessions since the newest stored one and merges them in; the Reload
    button reads the complete history again, still merging, so nothing the
    wallbox has already dropped from its own log is lost. Only the fields the
    integration uses are stored, see slim_session().
    """

    def __init__(
        self, hass: HomeAssistant, host: str, api_port: int, password: str,
        price_per_kwh: float, entry_id: str
    ) -> None:
        super().__init__(hass, f"{DOMAIN}_sessions", host, api_port, password)
        self._price = price_per_kwh
        self._vehicles: dict[str, str] = {}
        self._raw: list = []
        self._read_full_history = False
        self._store = Store(hass, SESSION_STORAGE_VERSION, SESSION_STORAGE_KEY.format(entry_id))

    async def async_load_stored(self) -> None:
        """Publish the stored sessions, so the entities are filled before the wallbox answers."""
        stored = await self._store.async_load()
        sessions = stored.get("sessions") if isinstance(stored, dict) else None
        if isinstance(sessions, list) and sessions:
            self._raw = [slim_session(raw) for raw in sessions]
            if self._raw != sessions:
                # 2.4.0-beta.1 stored the complete wallbox records, including
                # names and tokens. Rewrite the file with the minimal fields.
                await self._store.async_save({"sessions": self._raw})
            self.async_set_updated_data(self._process(self._raw))

    async def async_refresh_full_history(self) -> None:
        """Read the complete history from the wallbox and merge it into the stored one."""
        self._read_full_history = True
        await self.async_request_refresh()

    def set_price(self, price: float) -> None:
        self._price = price

    @property
    def currency(self) -> str:
        """Currency of the costs: the Home Assistant currency (Settings → System → General)."""
        return self.hass.config.currency

    def set_vehicles(self, vehicles: dict[str, str]) -> None:
        self._vehicles = vehicles

    @property
    def vehicles(self) -> dict[str, str]:
        """RFID → name mapping currently in effect."""
        return self._vehicles

    def reprocess_cached(self) -> None:
        """Recompute names, costs and totals from cached data, without calling the API."""
        if self._raw:
            self.async_set_updated_data(self._process(self._raw))

    async def _async_update_data(self) -> dict[str, Any]:
        since = None if self._read_full_history else incremental_start(self._raw)
        self._read_full_history = False
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            ) as session:
                token = await authenticate_installer(session, self._base_url, self._password)
                fetched = await self._fetch_sessions(session, token, since)
            merged = merge_sessions(self._raw, [slim_session(raw) for raw in fetched])
            if merged != self._raw:
                self._raw = merged
                await self._store.async_save({"sessions": merged})
            return self._process(self._raw)
        except InvalidCredentials as err:
            raise ConfigEntryAuthFailed("Installer password was rejected") from err
        except Exception as err:
            if self._raw:
                # Keep showing what is stored instead of turning every entity unavailable.
                _LOGGER.warning(
                    "Charging history not refreshed (%r), keeping the %d stored sessions",
                    err, len(self._raw),
                )
                return self._process(self._raw)
            raise UpdateFailed(f"Session API error: {err!r}") from err

    async def _fetch_sessions(
        self, session: aiohttp.ClientSession, token: str, since: str | None = None
    ) -> list:
        """Fetch the sessions since `since` (default: the whole history), page by page.

        The endpoint returns at most SESSION_PAGE_SIZE entries per call (issue
        #16). Paging stops at the total reported by the wallbox, at the first
        short page, or when a page brings nothing new, which would mean the
        wallbox ignores `skip`.
        """
        sessions: dict[str, dict] = {}
        for page in range(SESSION_MAX_PAGES):
            async with session.get(
                f"{self._base_url}/ChargingTransactionHistory/ReadFromTo",
                headers={"Authorization": f"Bearer {token}"},
                params={
                    "skip": page * SESSION_PAGE_SIZE,
                    "take": SESSION_PAGE_SIZE,
                    "from": since or SESSION_HISTORY_START,
                    "to": "2099-12-31T23:59:59.000Z",
                },
            ) as r:
                r.raise_for_status()
                data = await r.json()
            batch = extract_sessions(data)
            known = len(sessions)
            sessions.update({session_key(raw): raw for raw in batch})
            total = data.get("count") if isinstance(data, dict) else None
            if (
                len(batch) < SESSION_PAGE_SIZE
                or len(sessions) == known
                or (isinstance(total, int) and len(sessions) >= total)
            ):
                return list(sessions.values())
        _LOGGER.warning("Charging history truncated after %d sessions", len(sessions))
        return list(sessions.values())

    def _process(self, raw: list) -> dict[str, Any]:
        sessions = []
        for parsed in parse_sessions(raw):
            rfid = parsed["rfid"]
            energy = parsed["energy_kwh"]
            vehicle = self._vehicles.get(rfid, rfid or "Unknown")
            sessions.append({
                "rfid": rfid,
                "vehicle": vehicle,
                "energy_kwh": round(energy, 3),
                "cost": round(energy * self._price, 2),
                "start": parsed["start"],
                "end": parsed["end"],
            })

        total_kwh = sum(s["energy_kwh"] for s in sessions)
        monthly: dict[str, Any] = {}
        vehicle_totals: dict[str, Any] = {}

        for s in sessions:
            month = s["start"][:7] if s["start"] else "Unknown"
            monthly.setdefault(month, {"kwh": 0.0, "cost": 0.0, "by_vehicle": {}})
            monthly[month]["kwh"] = round(monthly[month]["kwh"] + s["energy_kwh"], 3)
            monthly[month]["cost"] = round(monthly[month]["cost"] + s["cost"], 2)
            v = s["vehicle"]
            monthly[month]["by_vehicle"].setdefault(v, {"kwh": 0.0, "cost": 0.0})
            monthly[month]["by_vehicle"][v]["kwh"] = round(
                monthly[month]["by_vehicle"][v]["kwh"] + s["energy_kwh"], 3
            )
            monthly[month]["by_vehicle"][v]["cost"] = round(
                monthly[month]["by_vehicle"][v]["cost"] + s["cost"], 2
            )
            vehicle_totals.setdefault(v, {"kwh": 0.0, "cost": 0.0})
            vehicle_totals[v]["kwh"] = round(vehicle_totals[v]["kwh"] + s["energy_kwh"], 3)
            vehicle_totals[v]["cost"] = round(vehicle_totals[v]["cost"] + s["cost"], 2)

        return {
            "sessions": sessions,
            "total_sessions": len(sessions),
            "total_kwh": round(total_kwh, 3),
            "total_cost": round(total_kwh * self._price, 2),
            "currency": self.currency,
            "price_per_kwh": self._price,
            "monthly_summary": [
                {"month": k, **v} for k, v in sorted(monthly.items(), reverse=True)
            ],
            "vehicle_totals": vehicle_totals,
            "last_session_kwh": sessions[0]["energy_kwh"] if sessions else 0.0,
            "last_vehicle": sessions[0]["vehicle"] if sessions else "",
        }


class SystemEventsCoordinator(WallboxApiCoordinator):
    """Reads the wallbox event log over the REST API.

    Replaces the command-line sensors and shell scripts of the earlier YAML setup.
    The endpoint pages at 100 entries unless take= is given, so ask for the limit
    explicitly and report the wallbox's own total alongside.
    """

    def __init__(
        self, hass: HomeAssistant, host: str, api_port: int, password: str
    ) -> None:
        super().__init__(hass, f"{DOMAIN}_events", host, api_port, password)
        self._last_data: dict[str, Any] | None = None

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=60)
            ) as session:
                token = await authenticate_installer(session, self._base_url, self._password)
                data = await self._fetch_events(session, token)
            data["last_success"] = datetime.now(timezone.utc).isoformat()
            data["stale"] = False
            self._last_data = data
            return data
        except InvalidCredentials as err:
            raise ConfigEntryAuthFailed("Installer password was rejected") from err
        except Exception as err:
            if self._last_data is not None:
                _LOGGER.warning(
                    "System events not refreshed (%r), keeping the last %d events",
                    err, len(self._last_data["events"]),
                )
                return {**self._last_data, "stale": True}
            raise UpdateFailed(f"System events API error: {err!r}") from err

    async def _fetch_events(
        self, session: aiohttp.ClientSession, token: str
    ) -> dict[str, Any]:
        async with session.get(
            f"{self._base_url}/Nonce"
        ) as r:  # the endpoint expects a fresh nonce alongside the token
            r.raise_for_status()
            nonce = (await r.text()).strip().strip('"')

        async with session.get(
            f"{self._base_url}/SystemEvents",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Nonce": nonce,
                "Cache-Control": "no-cache",
            },
            params={"skip": 0, "take": API_EVENT_LIMIT},
        ) as r:
            r.raise_for_status()
            payload = await r.json()

        raw = payload.get("list", []) if isinstance(payload, dict) else []
        events = [
            {
                "timestamp": e.get("timestamp") or e.get("@t") or "",
                # parsedSeverity carries the real level; "severity" is Error for
                # every entry on protocol 1.5 firmware and cannot be used.
                "level": e.get("parsedSeverity") or "Unknown",
                "event_id": e.get("shortcutWithEventId") or "",
                "description": e.get("description") or "",
                "source": e.get("sourceContext") or "",
            }
            for e in raw
        ]
        events.sort(key=lambda e: e["timestamp"], reverse=True)

        return {
            "events": events,
            "fetched": len(events),
            "total": payload.get("count", len(events)) if isinstance(payload, dict) else len(events),
            "levels": sorted({e["level"] for e in events if e["level"]}),
            "event_ids": sorted({e["event_id"] for e in events if e["event_id"]}),
        }


class FirmwareUpdateCoordinator(WallboxApiCoordinator):
    """Reads firmware update information from the wallbox REST API.

    The wallbox provides two endpoints:
    - /Update/check: triggers online update check and returns available version or null
    - /Update: returns currently installed versions for ComBoard, HMI, and baseboard

    Update check runs daily at 00:00 local time, plus once at startup.
    The coordinator fetches both endpoints to combine installed and available versions.
    """

    def __init__(
        self, hass: HomeAssistant, host: str, api_port: int, password: str,
        article_number: str
    ) -> None:
        super().__init__(hass, f"{DOMAIN}_firmware", host, api_port, password)
        self.update_interval = None
        self._article_number = article_number

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            ) as session:
                token = await authenticate_installer(session, self._base_url, self._password)
                data = await self._fetch_update_info(session, token)
            return data
        except InvalidCredentials as err:
            raise ConfigEntryAuthFailed("Installer password was rejected") from err
        except ConfigEntryAuthFailed:
            raise
        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Firmware update API error: {err}") from err

    async def _fetch_update_info(
        self, session: aiohttp.ClientSession, token: str
    ) -> dict[str, Any]:
        """Fetch installed and available firmware versions."""
        # Step 1: Check for available updates from /Update/check first
        async with session.get(
            f"{self._base_url}/Nonce"
        ) as r:
            r.raise_for_status()
            nonce = (await r.text()).strip().strip('"')

        available: dict[str, Any] | None = None
        async with session.get(
            f"{self._base_url}/Update/check",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Nonce": nonce,
            },
        ) as r:
            r.raise_for_status()
            check_payload = await r.json()
            if isinstance(check_payload, dict):
                update_data = check_payload.get("update")
                if update_data and isinstance(update_data, dict):
                    available = update_data

        # Step 2: Get installed versions from /Update
        async with session.get(
            f"{self._base_url}/Nonce"
        ) as r:
            r.raise_for_status()
            nonce = (await r.text()).strip().strip('"')

        installed_versions: dict[str, str] = {}
        last_check_timestamp: str = ""
        async with session.get(
            f"{self._base_url}/Update",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Nonce": nonce,
            },
        ) as r:
            r.raise_for_status()
            payload = await r.json()
            if isinstance(payload, dict) and "versions" in payload:
                for v in payload["versions"]:
                    if isinstance(v, dict):
                        name = v.get("name", "")
                        software = v.get("software", "")
                        if name and software:
                            installed_versions[name] = software
                last_check_timestamp = payload.get("lastCheckTimestamp", "")

        # Determine ComBoard versions
        installed_com = installed_versions.get("ComBoard", "")

        # Blocker 3: If no available update or update is not compatible, latest = installed
        update_available = False
        latest_com = installed_com
        if available:
            compatible = available.get("compatibleArticles", [])
            if isinstance(compatible, list):
                for pattern in compatible:
                    if isinstance(pattern, str) and pattern:
                        try:
                            if re.fullmatch(pattern, self._article_number):
                                update_available = True
                                latest_com = available.get("version", installed_com)
                                break
                        except re.error:
                            # Invalid regex pattern, fall back to literal match
                            if pattern == self._article_number:
                                update_available = True
                                latest_com = available.get("version", installed_com)
                                break

        # Build summary from changelog (max 255 chars)
        summary = ""
        if available and update_available:
            abstract = available.get("abstract", "")
            bullets: list[str] = []
            changelog = available.get("extendedChangeLog", [])
            if isinstance(changelog, list):
                for item in changelog:
                    if isinstance(item, dict):
                        for b in item.get("bullets", []):
                            if isinstance(b, dict):
                                desc = b.get("description", "")
                                if desc:
                                    bullets.append(desc)
            if bullets:
                summary = f"{abstract} " + " | ".join(bullets[:3])
            else:
                summary = abstract
        summary = summary.strip()[:255] if len(summary) > 255 else summary.strip()

        # Blocker 4: Use lastCheckTimestamp from /Update response
        last_check = last_check_timestamp if last_check_timestamp else ""

        # automatic_update comes from /Update response
        automatic_update = payload.get("automaticUpdate", "None") if isinstance(payload, dict) else "None"

        # Parse release_date (API returns YYYY-MM-DD, HA expects ISO format)
        release_date = ""
        if available and update_available:
            date_str = available.get("releaseDate", "")
            if date_str:
                # "2026-11-30" -> "2026-11-30T00:00:00Z"
                release_date = f"{date_str}T00:00:00Z"

        # is_critical only True when update_available is True
        is_critical = available.get("isCritical", False) if available and update_available else False

        return {
            "installed": installed_com,
            "latest": latest_com,
            "release_date": release_date,
            "is_critical": is_critical,
            "summary": summary,
            "last_check": last_check,
            "automatic_update": automatic_update,
            "hmi_version": installed_versions.get("HMI", ""),
            "baseboard_version": installed_versions.get("Basisboard", ""),
            "update_available": update_available,
        }
