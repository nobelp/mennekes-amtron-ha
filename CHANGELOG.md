# Changelog

Alle wesentlichen Änderungen an diesem Projekt. Versionierung nach
[Semantic Versioning](https://semver.org/lang/de/).

*All notable changes to this project. Versioning follows
[Semantic Versioning](https://semver.org/).*

---

## [2.5.0] - 2026-12-18

Die Firmware der Wallbox erscheint als Update-Entität in Home Assistant (Issue [#19](https://github.com/nobelp/mennekes-amtron-ha/issues/19)), und die Systemereignisse bleiben bei einem Timeout der Wallbox sichtbar (Issue [#18](https://github.com/nobelp/mennekes-amtron-ha/issues/18)). Enthält alles aus 2.5.0-beta.1 bis 2.5.0-beta.3.

*The wallbox firmware shows up as an update entity in Home Assistant (issue [#19](https://github.com/nobelp/mennekes-amtron-ha/issues/19)), and the system events stay visible when the wallbox times out (issue [#18](https://github.com/nobelp/mennekes-amtron-ha/issues/18)). Contains everything from 2.5.0-beta.1 to 2.5.0-beta.3.*

> **Nach dem Update:** Home Assistant neu starten. Ein selbst angepasstes Dashboard wird nicht automatisch geändert, die neue Karte steht in `dashboards/wallbox_dashboard_integration.yaml`.
>
> *After the update: restart Home Assistant. A dashboard you customised yourself is not changed automatically, the new card is in `dashboards/wallbox_dashboard_integration.yaml`.*

### Hinzugefügt / Added

- **Firmware-Update-Entität:** zeigt die installierte ComBoard-Version und, falls für die Artikelnummer der Wallbox freigegeben, die verfügbare Version mit Release-Notes. Nur Anzeige: Die Integration installiert nichts, das Update wird weiterhin in der Weboberfläche der Wallbox gestartet. *Firmware update entity: shows the installed ComBoard version and, if released for the article number of the wallbox, the available version with release notes. Display only: the integration installs nothing, the update is still started in the web interface of the wallbox.*
- Prüfung täglich um 00:00 Ortszeit und einmal beim Start, dazu die Taste **Check firmware update**. *Check daily at 00:00 local time and once at startup, plus the button **Check firmware update**.*
- Dashboard-Karte **Daten & Integration**: Firmware installiert und verfügbar, Update-Status, letzte Prüfung, installierte und verfügbare Integrationsversion inklusive Beta. Eine Beta erscheint nur, wenn der HACS-Schalter "Pre-release" an ist und sie neuer ist als die letzte offizielle Version. *Dashboard card **Daten & Integration**: firmware installed and available, update status, last check, installed and available integration version including beta. A beta only shows up when the HACS switch "Pre-release" is on and it is newer than the last official version.*
- Neue Attribute `last_success` und `stale` am Sensor **System Events**. *New attributes `last_success` and `stale` on the **System Events** sensor.*

### Geändert / Changed

- Antwortet die Wallbox nicht, behält **System Events** die zuletzt gelesenen Ereignisse statt `unavailable` zu werden, und im Log erscheint eine Warnung. Nur ohne bisherigen Stand bleibt der Sensor `unavailable`. Der Stand wird nicht auf Disk gespeichert. Das Dashboard zeigt "Letzter erfolgreicher Abruf" und einen Hinweis, wenn die Wallbox nicht erreichbar ist. *If the wallbox does not answer, **System Events** keeps the last read events instead of becoming `unavailable`, and a warning is logged. Only without a previous state does the sensor stay `unavailable`. The state is not stored on disk. The dashboard shows "Letzter erfolgreicher Abruf" and a note when the wallbox is unreachable.*

### Behoben / Fixed

- Übersetzungen der Attribute im Format, das hassfest verlangt. *Attribute translations in the format hassfest requires.*

### Ansicht / View

Firmware und Integration in Home Assistant (Dashboard wallbox-config, Karte "Daten & Integration"):

*Firmware and integration in Home Assistant (dashboard wallbox-config, card "Daten & Integration"):*

![Karte Daten und Integration mit installierter und verfügbarer Firmware, Update-Status und Integrationsversion](docs/images/ha-firmware-integration-card.png)

## [2.5.0-beta.2] - 2026-12-17

Tägliche Firmware-Prüfung um 00:00 Ortszeit, Dashboard-Karte mit Firmware installiert/verfügbar/Status/letzte Prüfung und Integration installiert/verfügbar inkl. Beta; Übersetzungen state_attributes (hassfest).

*Daily firmware check at 00:00 local time, dashboard card with firmware installed/available/status/last check and integration installed/available incl. beta; state_attributes translations (hassfest).*

> **Nach dem Update:** Home Assistant neu starten.
>
> *After the update: restart Home Assistant.*

### Geändert / Changed

- `FirmwareUpdateCoordinator`: kein 24-h-Intervall ab HA-Start mehr, sondern tägliche Prüfung um 00:00 Ortszeit (plus einmal beim Start). *`FirmwareUpdateCoordinator`: no 24 h interval from HA startup anymore, but daily check at 00:00 local time (plus once at startup).*
- Dashboard-Karte **Daten & Integration** mit Firmware-Informationen: installiert, verfügbar, Status, letzte Prüfung, Button zum manuellen Suchen; Integration installiert/verfügbar inkl. Beta (HACS/Pre-release). *Dashboard card **Data & Integration** with firmware information: installed, available, status, last check, button for manual search; integration installed/available incl. beta (HACS/pre-release).*

### Behoben / Fixed

- Übersetzungen: `state_attributes` als Mapping statt einfacher Strings (hassfest-Prüfung). *Translations: `state_attributes` as mapping instead of simple strings (hassfest validation).*

---

## [2.5.0-beta.1] - 2026-12-17

Die Firmware-Version der Wallbox wird jetzt in Home Assistant angezeigt. Der Benutzer sieht die installierte ComBoard-Version, die neueste verfügbare Version, ob ein Update kritisch ist und wann zuletzt nach Updates gesucht wurde. Ein Update wird nur gemeldet, wenn die Artikelnummer der Wallbox mit der des Updates kompatibel ist (Issue [#19](https://github.com/nobelp/mennekes-amtron-ha/issues/19)).

*The wallbox firmware version is now shown in Home Assistant. The user sees the installed ComBoard version, the latest available version, whether an update is critical, and when updates were last checked. An update is only reported if the wallbox's article number is compatible with the update (issue [#19](https://github.com/nobelp/mennekes-amtron-ha/issues/19)).*

> **Nach dem Update:** Home Assistant neu starten.
>
> *After the update: restart Home Assistant.*

### Hinzugefügt / Added

- Neue Entität `update.mennekes_amtron_firmware` zeigt ComBoard-Version und verfügbare Updates. *New entity `update.mennekes_amtron_firmware` shows the ComBoard version and available updates.*
- Neue Taste `button.mennekes_amtron_check_firmware_update` löst manuell die Suche nach Updates aus. *New button `button.mennekes_amtron_check_firmware_update` triggers manual update search.*
- `update.mennekes_amtron_firmware` hat das Attribut `automatic_update` (String, z. B. `"None"`), `is_critical` (bool), `release_date` (ISO 8601), `last_check` (ISO 8601), `hmi_version` und `baseboard_version`. *`update.mennekes_amtron_firmware` has attributes `automatic_update` (string, e.g. `"None"`), `is_critical` (bool), `release_date` (ISO 8601), `last_check` (ISO 8601), `hmi_version`, and `baseboard_version`.*
- Dashboard-Einträge für Update-Entität und Update-Check-Button in den Karten **Daten & Integration**. *Dashboard entries for update entity and update check button in the **Data & Integration** cards.*
- Keine Installation aus Home Assistant — die API-Endpunkte `/Update/configuration`, `/Update/upload` und `/Update/install` werden nicht aufgerufen. *No installation from Home Assistant — the API endpoints `/Update/configuration`, `/Update/upload` and `/Update/install` are not called.*

### Geändert / Changed

- `FirmwareUpdateCoordinator` ruft zuerst `/Update/check` auf (Online-Suche), danach `/Update` (installierte Versionen) und wertet `compatibleArticles` gegen die Artikelnummer der Wallbox aus. *`FirmwareUpdateCoordinator` first calls `/Update/check` (online search), then `/Update` (installed versions) and matches `compatibleArticles` against the wallbox's article number.*

---

## [2.4.0] - 2026-12-01

Die Ladehistorie wird vollständig gelesen, in Home Assistant gespeichert und nur noch inkrementell abgerufen. **Last Vehicle**, **Last Session Energy**, die Summen und die RFID-Auswahl bleiben auch bei mehr als 100 Ladevorgängen aktuell (Issue [#16](https://github.com/nobelp/mennekes-amtron-ha/issues/16), gemeldet von [@chribeck1812](https://github.com/chribeck1812)), und ein Timeout des langsamen Wallbox-Webservers macht die Sitzungsentitäten nicht mehr `unavailable` (Issue [#17](https://github.com/nobelp/mennekes-amtron-ha/issues/17)).

*The charging history is now read completely, stored in Home Assistant and only fetched incrementally. **Last Vehicle**, **Last Session Energy**, the totals and the RFID selection stay up to date with more than 100 charging sessions (issue #16, reported by [@chribeck1812](https://github.com/chribeck1812)), and a timeout of the slow wallbox web server no longer makes the session entities `unavailable` (issue #17).*

> **Nach dem Update:** Home Assistant neu starten. Der erste Abruf liest die gesamte Historie und speichert sie, danach werden nur neue Sessions geholt.
>
> *After the update: restart Home Assistant. The first read fetches and stores the whole history, afterwards only new sessions are fetched.*

### Hinzugefügt / Added

- Die Sessions werden dauerhaft in `.storage/` gespeichert und beim Start sofort angezeigt, auch wenn die Wallbox nicht antwortet. Beim Entfernen der Integration wird die Datei gelöscht. *Sessions are persisted in `.storage/` and shown immediately at startup, even when the wallbox does not answer. The file is deleted when the integration is removed.*
- Gespeichert werden nur Start, Ende, Energie und RFID-Tag (Datensparsamkeit). Namen der Tag-Inhaber, User-Token und weitere Rohfelder der Wallbox werden nicht abgelegt. *Only start, end, energy and RFID tag are stored (data minimisation). Names of the tag holders, user token and other raw fields of the wallbox are not stored.*
- Neue Taste **Reload full charging history**: liest die komplette Historie erneut und fügt sie den gespeicherten Sessions hinzu. *New button **Reload full charging history**: reads the complete history again and merges it into the stored sessions.*

### Geändert / Changed

- **Refresh charging history** holt nur Sessions seit dem Start der zuletzt gespeicherten Sitzung (mit einem Tag Überlappung, damit eine laufende Sitzung abgeschlossen wird). *Fetches only sessions since the start of the newest stored session (with one day of overlap so a session that was still running is completed).*
- Schlägt ein Abruf fehl, bleiben die gespeicherten Sessions sichtbar und es erscheint eine Warnung im Log. Nur ohne gespeicherte Daten bleiben die Entitäten `unavailable`. *If a read fails, the stored sessions stay visible and a warning is logged. Only without stored data do the entities stay `unavailable`.*
- Eine Sitzung wird über Startzeit und RFID-Tag erkannt. *A session is identified by start time and RFID tag.*

### Behoben / Fixed

- Die Wallbox liefert die Ladehistorie ältester Eintrag zuerst und höchstens 100 Einträge pro Abruf. Die Integration las nur diese erste Seite, ab dem 101. Ladevorgang blieben die Sitzungsentitäten auf dem 100. Eintrag stehen, und neue RFID-Tags erschienen nicht in der Auswahl. Die Historie wird jetzt seitenweise abgerufen, bis alle Ladevorgänge gelesen sind. Der Abruf bricht ab, wenn eine Seite keine neuen Sessions bringt (Wallbox ignoriert `skip`). *The wallbox returns the charging history oldest entry first and at most 100 entries per request. The integration only read that first page, so from the 101st session on the session entities stayed on the 100th entry and new RFID tags did not show up in the selection. The history is now fetched page by page until all sessions are read. Paging stops when a page brings no new sessions (wallbox ignores `skip`).*

> **Hinweis:** Backups und Snapshots aus der Beta 2.4.0-beta.1 enthalten noch die ausführliche Datei mit Namen der Tag-Inhaber. *Backups and snapshots made with the beta 2.4.0-beta.1 still contain the detailed file with names of the tag holders.*

## [2.3.5] - 2026-11-21

Die Log-Warnung des Recorders zu den Attributen des Sensors **System Events** verschwindet (Issue [#15](https://github.com/nobelp/mennekes-amtron-ha/issues/15)).

*The recorder log warning about the attributes of the **System Events** sensor goes away (issue [#15](https://github.com/nobelp/mennekes-amtron-ha/issues/15)).*

> **Nach dem Update:** Home Assistant neu starten.
>
> *After the update: restart Home Assistant.*

### Behoben / Fixed

- Die Attribute `events`, `levels` und `event_ids` des Sensors **System Events** werden nicht mehr in die Recorder-Datenbank geschrieben. Die Ereignisliste überschreitet das Limit des Recorders von 16384 Bytes pro Zustand. Home Assistant verwarf dann alle Attribute und schrieb bei jeder Aktualisierung eine Warnung ins Log. Für das Dashboard und Templates ändert sich nichts, `state_attr(..., 'events')` liefert die Liste weiterhin. Nur ein Verlauf der Liste wird nicht mehr gespeichert, der ohnehin nicht nutzbar war. Die „Bekannte Einschränkung“ aus 2.3.4 entfällt damit. *The `events`, `levels` and `event_ids` attributes of the **System Events** sensor are no longer written to the recorder database. The event list exceeds the recorder limit of 16384 bytes per state; Home Assistant then dropped all attributes and logged a warning on every update. Nothing changes for the dashboard and templates, `state_attr(..., 'events')` still returns the list. Only a history of the list is no longer stored, which was of no use anyway. This resolves the "known limitation" of 2.3.4.*

## [2.3.4] - 2026-11-21

Die Integration überlastet die Wallbox nach einem Abbruch der Modbus-Sitzung nicht mehr (Issue [#13](https://github.com/nobelp/mennekes-amtron-ha/issues/13), gemeldet und analysiert von [@ePiccio](https://github.com/ePiccio)), und ein langsamer Webserver der Wallbox hält das Laden der Integration nicht mehr auf (Issue [#14](https://github.com/nobelp/mennekes-amtron-ha/issues/14)).

*The integration no longer overloads the wallbox after the Modbus session was dropped (issue [#13](https://github.com/nobelp/mennekes-amtron-ha/issues/13), reported and analysed by [@ePiccio](https://github.com/ePiccio)), and a slow wallbox web server no longer holds up loading the integration (issue [#14](https://github.com/nobelp/mennekes-amtron-ha/issues/14)).*

> **Nach dem Update:** Home Assistant neu starten.
>
> *After the update: restart Home Assistant.*

### Geändert / Changed

- Der automatische Wiederverbindungsversuch von pymodbus ist abgeschaltet (`reconnect_delay=0`). Die Integration verbindet bei jeder Aktualisierung selbst neu. Nach einem Verbindungsabbruch erfolgt der nächste Versuch daher erst mit der nächsten Aktualisierung (Standard: 30 s). *The automatic reconnect of pymodbus is disabled (`reconnect_delay=0`). The integration reconnects on every update itself. After a dropped connection the next attempt therefore happens with the next update (default: 30 s).*

### Behoben / Fixed

- Ein nicht mehr verbundener Modbus-Client wird jetzt geschlossen, bevor ein neuer erzeugt wird (#13). Vorher blieben die alten Clients bestehen und verbanden sich im Hintergrund endlos neu. Die Wallbox bedient nur einen Modbus-Client gleichzeitig, daher wuchs die Zahl der Sitzungen, bis weder Modbus noch die Weboberfläche der Wallbox antworteten. Erst ein Neustart von Home Assistant gab die Verbindungen frei. *A Modbus client that is no longer connected is now closed before a new one is created (#13). Previously the old clients stayed alive and kept reconnecting in the background forever. The wallbox serves one Modbus client at a time, so the number of sessions grew until neither Modbus nor the wallbox web interface answered. Only a Home Assistant restart released the connections.*
- Die Sessions und die Systemereignisse werden nach dem Start im Hintergrund geladen, nicht mehr währenddessen (#14). Vorher konnte eine Wallbox, die die Antwort der Weboberfläche nicht vollständig lieferte, das Laden bis zu 90 s aufhalten. Wurde es dabei abgebrochen (etwa durch erneutes Neuladen), blieben alle Entitäten `unavailable`, obwohl Modbus funktionierte. Die Modbus-Sensoren stehen jetzt sofort bereit, die Ladehistorie und die Ereignisse folgen, sobald die Wallbox antwortet. Ein abgelehntes Installateur-Passwort startet weiterhin die erneute Anmeldung. *Sessions and system events are loaded in the background after startup instead of during it (#14). Previously a wallbox that did not deliver the web interface response completely could hold the loading for up to 90 s. If it was cancelled meanwhile (for example by reloading again), every entity stayed `unavailable` although Modbus worked. The Modbus sensors are now ready immediately; the charging history and events follow as soon as the wallbox answers. A rejected installer password still starts the re-authentication.*

### Bekannte Einschränkung / Known limitation

- Der Sensor **System Events** legt die Ereignisliste in seinen Attributen ab. Home Assistant meldet dazu im Log, dass die Attribute die Grenze von 16384 Bytes des Recorders überschreiten. Die Funktion ist nicht beeinträchtigt. *The **System Events** sensor stores the event list in its attributes. Home Assistant logs that the attributes exceed the recorder limit of 16384 bytes. The function is not affected.*

## [2.3.3] - 2026-11-18

Der Sensor **Vehicle State** zeigt wieder den Fahrzeugzustand statt `Unknown` (Issue [#12](https://github.com/nobelp/mennekes-amtron-ha/issues/12)).

*The **Vehicle State** sensor shows the vehicle state again instead of `Unknown` (issue [#12](https://github.com/nobelp/mennekes-amtron-ha/issues/12)).*

### Geändert / Changed

- Die Zustände des Sensors **Vehicle State** werden jetzt übersetzt (Deutsch/Englisch), z. B. `B – Verbunden` statt `B – Connected`. Der Sensor ist nun ein Enum-Sensor; die internen Zustandswerte lauten `a_not_connected`, `b_connected`, `c_charging`, `d_charging_ventilation`, `e_error`. Automatisierungen, die den Text `B – Connected` o. ä. abfragen, müssen auf diese Werte angepasst werden. Unbekannte Registerwerte ergeben `unknown`. *The states of the **Vehicle State** sensor are now translated (German/English), e.g. `B – Verbunden` instead of `B – Connected`. The sensor is now an enum sensor; the internal state values are `a_not_connected`, `b_connected`, `c_charging`, `d_charging_ventilation`, `e_error`. Automations that compare against text such as `B – Connected` must be updated to these values. Unknown register values result in `unknown`.*

### Behoben / Fixed

- Fahrzeugzustand (Register 122) und CP-Verfügbarkeit (Register 124) werden einzeln gelesen. Register 123 ist nicht lesbar; die bisherige Blocklesung 122–124 scheiterte mit Modbus-Exception 0x02, daher blieben beide Werte leer. *Vehicle state (register 122) and CP availability (register 124) are read individually. Register 123 is not readable; the former block read 122–124 failed with Modbus exception 0x02, leaving both values unset.*

## [2.3.2] - 2026-11-05

Der Regler **HEMS Current Limit** reicht jetzt bis 32 A statt 16 A (Issue [#11](https://github.com/nobelp/mennekes-amtron-ha/issues/11)).

*The **HEMS Current Limit** slider now goes up to 32 A instead of 16 A (issue [#11](https://github.com/nobelp/mennekes-amtron-ha/issues/11)).*

> **Hinweis zum Test:** Getestet wurde nur bis 16 A, weil keine 22-kW-Anlage zur Verfügung steht. Das Verhalten oberhalb von 16 A ist ungetestet; Rückmeldungen von 22-kW-Besitzern sind willkommen. Bei 11-kW-Geräten (16 A) wird nicht überprüft, ob die Wallbox Werte über 16 A begrenzt — das ist angenommen, aber nicht verifiziert.
>
> *Testing note: only tested up to 16 A because no 22 kW installation is available. Behaviour above 16 A is untested; feedback from 22 kW owners is welcome. On 11 kW devices (16 A) it was not verified that the wallbox limits values above 16 A — this is assumed, not verified.*

Vielen Dank an [@PanzerTeo](https://github.com/PanzerTeo), der den Fehler an einer AMTRON 4You 560 22 C2 gemeldet und die Lösung vorgeschlagen hat. *Thanks to [@PanzerTeo](https://github.com/PanzerTeo) for reporting the issue on an AMTRON 4You 560 22 C2 and proposing the fix.*

### Behoben / Fixed

- `number.mennekes_amtron_hems_current_limit` erlaubt 0–32 A (vorher 0–16 A), passend zu `Safe Current` und zu 22-kW-Geräten. *`number.mennekes_amtron_hems_current_limit` allows 0–32 A (previously 0–16 A), matching `Safe Current` and 22 kW devices.*
- Manuelle Installation: `input_number.wallbox_hems_current_limit` hat ebenfalls das Maximum 32. Die Dokumentation nennt 6–32 A statt 6–16 A. *Manual installation: `input_number.wallbox_hems_current_limit` also has a maximum of 32. The documentation states 6–32 A instead of 6–16 A.*

## [2.3.1] - 2026-10-20

Korrigiert die Ladehistorie der Firmware 1.6.46 (Issue [#10](https://github.com/nobelp/mennekes-amtron-ha/issues/10)). Ältere Firmware wird weiterhin unterstützt. Vorab als Pre-release [2.3.1-beta.1](https://github.com/nobelp/mennekes-amtron-ha/releases/tag/v2.3.1-beta.1) veröffentlicht.

*Fixes the charging history on firmware 1.6.46 (issue [#10](https://github.com/nobelp/mennekes-amtron-ha/issues/10)). Older firmware is still supported. Previously released as pre-release [2.3.1-beta.1](https://github.com/nobelp/mennekes-amtron-ha/releases/tag/v2.3.1-beta.1).*

Vielen Dank an [@Jirka-Eh](https://github.com/Jirka-Eh), der den Fehler mit der Firmware 1.6.46 gemeldet und die Lösung vorgeschlagen hat. *Thanks to [@Jirka-Eh](https://github.com/Jirka-Eh) for reporting the firmware 1.6.46 issue and proposing the fix.*

### Behoben / Fixed

- Firmware 1.6.46 liefert die Sessions in einem Container `list` und mit anderen Feldnamen (`startTimestamp`, `stopTimestamp`, `chargedEnergy`, `userToken.identifier`). Die Integration erkennt beides. Vorher waren Sessions leer, bzw. Energie, RFID und Zeiten fehlten. *Firmware 1.6.46 returns sessions in a `list` container with different field names. The integration reads both formats. Previously sessions were empty, or energy, RFID and times were missing.*
- Die Sessions werden nach Startzeit absteigend sortiert, unabhängig von der Reihenfolge der Antwort. Dadurch zeigen „Letztes Fahrzeug“ und „Letzte Ladeenergie“ die neueste Session. Vorher wurde nach einem Feld sortiert, das es bei 1.6.46 nicht gibt. *Sessions are sorted newest first by start time, whatever order the response uses. "Last vehicle" and "last charging energy" therefore show the newest session. Previously the sort used a field that firmware 1.6.46 does not provide.*
- `userToken` mit `null` führt nicht mehr zu einem Fehler. *A `null` `userToken` no longer causes an error.*
- Liefert die Wallbox mehr Sessions, als in einer Abfrage geladen werden, steht das jetzt im Protokoll. *If the wallbox reports more sessions than one request returns, this is now logged.*

### Hinzugefügt / Added

- Tests für das Parsing der Sessions (`tests/`, ausführbar mit `pytest -q tests` nach `pip install -r requirements-test.txt`). *Tests for session parsing (`tests/`, run with `pytest -q tests` after `pip install -r requirements-test.txt`).*

## [2.3.0] - 2026-10-19

Das Installer-Passwort wird beim Einrichten geprüft, und bei geändertem Passwort fragt die Integration neu an. Außerdem Korrekturen aus dem HACS-Review.

*The installer password is now checked during setup, and the integration asks for it again when it has changed. Also fixes from the HACS review.*

### Hinzugefügt / Added

- Neuanmeldung: Lehnt die Wallbox das Installer-Passwort ab, fordert Home Assistant zur Eingabe des aktuellen Passworts auf. *Reauthentication: when the wallbox rejects the installer password, Home Assistant asks for the current one.*
- `max_current_ev` wird jetzt aus Register 715 gelesen. *`max_current_ev` is now read from register 715.*

### Geändert / Changed

- Der Schalter „CP Availability“ ist entfernt, da Register 124 in Protokollversion 1.5 nur lesbar ist. Sein Registereintrag wird beim Update automatisch bereinigt. *The "CP Availability" switch is removed because register 124 is read-only in protocol version 1.5. Its registry entry is cleaned up automatically on update.*
- `total_kwh` und `total_sessions` nutzen `state_class: total` statt `total_increasing`, weil die Werte aus den letzten Sessions berechnet werden und sinken können. *`total_kwh` and `total_sessions` use `state_class: total` instead of `total_increasing`, because they are computed from the most recent sessions and can decrease.*

### Behoben / Fixed

- Das Einrichten prüft jetzt das Installer-Passwort. Vorher wurde nur der unauthentifizierte Endpunkt `PublicInfo` abgefragt, sodass ein falsches Passwort akzeptiert wurde. *Setup now verifies the installer password. Previously only the unauthenticated `PublicInfo` endpoint was queried, so a wrong password was accepted.*
- Schlägt die Anmeldung beim Start fehl, wird das nicht mehr stillschweigend ignoriert; Fehler beim Laden der Session- und Ereignisdaten werden protokolliert. *A failed login at startup is no longer ignored silently; errors while loading session and event data are logged.*
## [2.2.1] - 2026-10-04

Die Dashboard-Ansichten **History** und **Systemereignisse** sind jetzt responsive
([#5](https://github.com/nobelp/mennekes-amtron-ha/issues/5)).

*The **History** and **System events** dashboard views are now responsive.*

### Geändert / Changed

- Bis einschliesslich 600 px Viewport-Breite (Handy) stehen alle Karten in voller Breite untereinander; ab 601 px gilt die breite PC-Ansicht. Umgesetzt mit zwei nativen `conditional`-Karten (`screen`-Bedingung) in `wallbox_dashboard.yaml`; Entitäten, Templates und Filter sind unverändert. *Up to 600 px viewport width (phone) all cards are stacked at full width; from 601 px the wide desktop layout applies. Implemented with two native `conditional` cards (`screen` condition) in `wallbox_dashboard.yaml`; entities, templates and filters are unchanged.*

---

## [2.2.0] - 2026-09-20

Stabile Version mit den Änderungen aus [PR #3](https://github.com/nobelp/mennekes-amtron-ha/pull/3) und [PR #4](https://github.com/nobelp/mennekes-amtron-ha/pull/4): Währungsunterstützung, Fehlerkorrekturen und bereinigte Dokumentationsbeispiele.

*Stable release including [PR #3](https://github.com/nobelp/mennekes-amtron-ha/pull/3) and [PR #4](https://github.com/nobelp/mennekes-amtron-ha/pull/4): currency support, fixes and cleaned-up documentation examples.*

Die Kostenberechnung folgt der Währung von Home Assistant — die Integration ist nicht mehr auf CHF
festgelegt.

*The cost calculation follows the Home Assistant currency — the integration is no longer fixed to
CHF.*

> **Nach dem Update:** Währung unter **Einstellungen → System → Allgemein** prüfen. Home Assistant
> steht ab Werk auf `EUR`; wer in CHF abrechnet, stellt dort `CHF` ein.
>
> *After the update: check the currency under **Settings → System → General**. Home Assistant
> defaults to `EUR`; if you bill in CHF, select `CHF` there.*

### Hinzugefügt / Added

| Deutsch | English |
|---------|---------|
| Die Integration nutzt die Währung von Home Assistant (**Einstellungen → System → Allgemein**), wie das Energie-Dashboard. Eine Änderung dort wirkt sofort, ohne Neustart. Der Strompreis wird in dieser Währung eingegeben. | The integration uses the Home Assistant currency (**Settings → System → General**), like the Energy dashboard. Changing it there takes effect immediately, no restart. The electricity price is entered in that currency. |
| `sensor.mennekes_amtron_total_cost` trägt die Home-Assistant-Währung als Einheit und die Geräteklasse `monetary`. | `sensor.mennekes_amtron_total_cost` carries the Home Assistant currency as its unit and the `monetary` device class. |
| Die Attribute `currency` und `price_per_kwh` an `sensor.mennekes_amtron_sessions_summary` sowie `currency` an `sensor.mennekes_amtron_known_vehicles`; das mitgelieferte Dashboard zeigt die Währung in den Kostenspalten. | The attributes `currency` and `price_per_kwh` on `sensor.mennekes_amtron_sessions_summary` and `currency` on `sensor.mennekes_amtron_known_vehicles`; the shipped dashboard shows the currency in the cost columns. |
| **Manuelle Installation:** Helfer `input_text.wallbox_currency` (Standard `CHF`) und `input_number.wallbox_price_per_kwh` — letzterer wurde in der Doku referenziert, aber nie mitgeliefert. `wallbox_dashboard.yaml` (Vollversion) zeigt die Währung aus dem Helfer; `wallbox_config.json` heisst der Preisschlüssel jetzt `price_per_kwh` (alter Schlüssel `price_per_kwh_chf` wird weiter gelesen). | **Manual installation:** helpers `input_text.wallbox_currency` (default `CHF`) and `input_number.wallbox_price_per_kwh` — the latter was referenced in the docs but never shipped. `wallbox_dashboard.yaml` (full version) shows the currency from the helper; in `wallbox_config.json` the price key is now `price_per_kwh` (legacy key `price_per_kwh_chf` still read). |

### Geändert / Changed

| Deutsch | English |
|---------|---------|
| **Dashboard-Anpassung nötig:** Das Attribut `cost_chf` je Ladevorgang in `sessions` heisst jetzt `cost`. Wer das Dashboard vor 2.2.0 eingefügt hat, ersetzt `s.cost_chf` durch `s.cost` oder fügt die neue Datei erneut ein. | **Dashboard update required:** the per-session attribute `cost_chf` in `sessions` is now `cost`. If you pasted the dashboard before 2.2.0, replace `s.cost_chf` with `s.cost` or paste the new file again. |
| `sensor.mennekes_amtron_total_cost` nutzt die Zustandsklasse `total` statt `total_increasing`, wie Home Assistant es für Geldbeträge verlangt. | `sensor.mennekes_amtron_total_cost` uses the `total` state class instead of `total_increasing`, as Home Assistant requires for monetary values. |
| **Manuelle Installation, Anpassung nötig:** Die Kosten-Template-Sensoren heissen jetzt `sensor.wallbox_kosten_gesamt` und `sensor.wallbox_kosten_aktueller_monat` (vorher mit `_chf`). Template-Sensoren können keine dynamische Einheit, daher tragen sie keine feste Einheit mehr, sondern das Attribut `currency`. `templates/wallbox.yaml`, `input_*_wallbox.yaml` und `wallbox_dashboard.yaml` neu kopieren; die alten `_chf`-Entitäten löschen. Im Fetch-Ergebnis heisst `cost_chf` jetzt `cost`, `total_cost_chf` jetzt `total_cost`. | **Manual installation, update required:** the cost template sensors are now `sensor.wallbox_kosten_gesamt` and `sensor.wallbox_kosten_aktueller_monat` (previously with `_chf`). Template sensors cannot have a dynamic unit, so they no longer carry a fixed unit but the attribute `currency`. Re-copy `templates/wallbox.yaml`, `input_*_wallbox.yaml` and `wallbox_dashboard.yaml`; delete the old `_chf` entities. In the fetch output `cost_chf` is now `cost`, `total_cost_chf` is now `total_cost`. |

### Behoben / Fixed

| Deutsch | English |
|---------|---------|
| Änderungen an Strompreis und Intervall unter **Konfigurieren** wurden gespeichert, aber nie angewendet — die Integration las weiterhin die Werte aus der Ersteinrichtung. Optionen haben jetzt Vorrang. | Changes to the electricity price and interval under **Configure** were stored but never applied — the integration kept reading the values from the initial setup. Options now take precedence. |
| Die Feldbezeichnungen im Einrichtungsdialog passten nicht zu den Feldschlüsseln (`electricity_price` statt `price_per_kwh`, `password` statt `api_password`), daher erschienen die technischen Namen. Ebenso die Fehlermeldungen. | The field labels in the setup dialog did not match the field keys (`electricity_price` instead of `price_per_kwh`, `password` instead of `api_password`), so the technical names were shown. Same for the error messages. |

---

## [2.2.0-beta.1] - 2026-08-23

Die Kostenberechnung folgt der Währung von Home Assistant — die Integration ist nicht mehr auf CHF
festgelegt.

*The cost calculation follows the Home Assistant currency — the integration is no longer fixed to
CHF.*

> **Nach dem Update:** Währung unter **Einstellungen → System → Allgemein** prüfen. Home Assistant
> steht ab Werk auf `EUR`; wer in CHF abrechnet, stellt dort `CHF` ein.
>
> *After the update: check the currency under **Settings → System → General**. Home Assistant
> defaults to `EUR`; if you bill in CHF, select `CHF` there.*

### Hinzugefügt / Added

| Deutsch | English |
|---------|---------|
| Die Integration nutzt die Währung von Home Assistant (**Einstellungen → System → Allgemein**), wie das Energie-Dashboard. Eine Änderung dort wirkt sofort, ohne Neustart. Der Strompreis wird in dieser Währung eingegeben. | The integration uses the Home Assistant currency (**Settings → System → General**), like the Energy dashboard. Changing it there takes effect immediately, no restart. The electricity price is entered in that currency. |
| `sensor.mennekes_amtron_total_cost` trägt die Home-Assistant-Währung als Einheit und die Geräteklasse `monetary`. | `sensor.mennekes_amtron_total_cost` carries the Home Assistant currency as its unit and the `monetary` device class. |
| Die Attribute `currency` und `price_per_kwh` an `sensor.mennekes_amtron_sessions_summary` sowie `currency` an `sensor.mennekes_amtron_known_vehicles`; das mitgelieferte Dashboard zeigt die Währung in den Kostenspalten. | The attributes `currency` and `price_per_kwh` on `sensor.mennekes_amtron_sessions_summary` and `currency` on `sensor.mennekes_amtron_known_vehicles`; the shipped dashboard shows the currency in the cost columns. |
| **Manuelle Installation:** Helfer `input_text.wallbox_currency` (Standard `CHF`) und `input_number.wallbox_price_per_kwh` — letzterer wurde in der Doku referenziert, aber nie mitgeliefert. `wallbox_dashboard.yaml` (Vollversion) zeigt die Währung aus dem Helfer; `wallbox_config.json` heisst der Preisschlüssel jetzt `price_per_kwh` (alter Schlüssel `price_per_kwh_chf` wird weiter gelesen). | **Manual installation:** helpers `input_text.wallbox_currency` (default `CHF`) and `input_number.wallbox_price_per_kwh` — the latter was referenced in the docs but never shipped. `wallbox_dashboard.yaml` (full version) shows the currency from the helper; in `wallbox_config.json` the price key is now `price_per_kwh` (legacy key `price_per_kwh_chf` still read). |

### Geändert / Changed

| Deutsch | English |
|---------|---------|
| **Dashboard-Anpassung nötig:** Das Attribut `cost_chf` je Ladevorgang in `sessions` heisst jetzt `cost`. Wer das Dashboard vor 2.2.0 eingefügt hat, ersetzt `s.cost_chf` durch `s.cost` oder fügt die neue Datei erneut ein. | **Dashboard update required:** the per-session attribute `cost_chf` in `sessions` is now `cost`. If you pasted the dashboard before 2.2.0, replace `s.cost_chf` with `s.cost` or paste the new file again. |
| `sensor.mennekes_amtron_total_cost` nutzt die Zustandsklasse `total` statt `total_increasing`, wie Home Assistant es für Geldbeträge verlangt. | `sensor.mennekes_amtron_total_cost` uses the `total` state class instead of `total_increasing`, as Home Assistant requires for monetary values. |
| **Manuelle Installation, Anpassung nötig:** Die Kosten-Template-Sensoren heissen jetzt `sensor.wallbox_kosten_gesamt` und `sensor.wallbox_kosten_aktueller_monat` (vorher mit `_chf`). Template-Sensoren können keine dynamische Einheit, daher tragen sie keine feste Einheit mehr, sondern das Attribut `currency`. `templates/wallbox.yaml`, `input_*_wallbox.yaml` und `wallbox_dashboard.yaml` neu kopieren; die alten `_chf`-Entitäten löschen. Im Fetch-Ergebnis heisst `cost_chf` jetzt `cost`, `total_cost_chf` jetzt `total_cost`. | **Manual installation, update required:** the cost template sensors are now `sensor.wallbox_kosten_gesamt` and `sensor.wallbox_kosten_aktueller_monat` (previously with `_chf`). Template sensors cannot have a dynamic unit, so they no longer carry a fixed unit but the attribute `currency`. Re-copy `templates/wallbox.yaml`, `input_*_wallbox.yaml` and `wallbox_dashboard.yaml`; delete the old `_chf` entities. In the fetch output `cost_chf` is now `cost`, `total_cost_chf` is now `total_cost`. |

### Behoben / Fixed

| Deutsch | English |
|---------|---------|
| Änderungen an Strompreis und Intervall unter **Konfigurieren** wurden gespeichert, aber nie angewendet — die Integration las weiterhin die Werte aus der Ersteinrichtung. Optionen haben jetzt Vorrang. | Changes to the electricity price and interval under **Configure** were stored but never applied — the integration kept reading the values from the initial setup. Options now take precedence. |
| Die Feldbezeichnungen im Einrichtungsdialog passten nicht zu den Feldschlüsseln (`electricity_price` statt `price_per_kwh`, `password` statt `api_password`), daher erschienen die technischen Namen. Ebenso die Fehlermeldungen. | The field labels in the setup dialog did not match the field keys (`electricity_price` instead of `price_per_kwh`, `password` instead of `api_password`), so the technical names were shown. Same for the error messages. |

---

## [2.1.1] – 2026-08-02

Die Integration erfüllt nun auch die hassfest-Prüfung für die Aufnahme in den
offiziellen HACS-Katalog. Das Laufzeitverhalten der Integration ist unverändert.

*The integration now also passes hassfest validation for inclusion in the
official HACS catalogue. Runtime behaviour is unchanged.*

### Geändert / Changed

| Deutsch | English |
|---------|---------|
| Offiziellen hassfest-Workflow ergänzt und Versionsnummer für den Katalog-Release auf 2.1.1 erhöht. | Added the official hassfest workflow and bumped the version to 2.1.1 for the catalogue release. |

---

## [2.1.0] – 2026-07-31

Systemereignisse und RFID-Zuordnung laufen jetzt ohne manuelle Installation.

*System events and RFID assignment now work without the manual installation.*

### Hinzugefügt / Added

| Deutsch | English |
|---------|---------|
| Die Integration liest das Ereignisprotokoll selbst über `GET /api/v1/SystemEvents`. Der Sensor `sensor.mennekes_amtron_system_events` liefert die Gesamtzahl als Zustand und die Einträge als Attribut. Command-Line-Sensoren, `shell_command` und die Python-Scripts sind dafür nicht mehr nötig. | The integration reads the event log itself via `GET /api/v1/SystemEvents`. The `sensor.mennekes_amtron_system_events` sensor exposes the total as its state and the entries as an attribute. Command-line sensors, `shell_command` and the Python scripts are no longer needed for this. |
| Filter für die Ereignisliste als Entitäten: `select.mennekes_amtron_event_level_filter`, `select.mennekes_amtron_event_id_filter` und `text.mennekes_amtron_event_search`. Die fünf YAML-Helfer entfallen. | Filters for the event list as entities: `select.mennekes_amtron_event_level_filter`, `select.mennekes_amtron_event_id_filter` and `text.mennekes_amtron_event_search`. The five YAML helpers are gone. |
| RFID-Zuordnung in der Integration: `select.mennekes_amtron_rfid` füllt sich automatisch aus der Ladehistorie, `text.mennekes_amtron_vehicle_name` nimmt den Namen auf, `button.mennekes_amtron_assign_vehicle` speichert die Zuordnung. | RFID assignment inside the integration: `select.mennekes_amtron_rfid` fills itself from the charging history, `text.mennekes_amtron_vehicle_name` takes the name, `button.mennekes_amtron_assign_vehicle` stores the mapping. |
| Die Zuordnung liegt in den Optionen des Konfigurationseintrags — kein `wallbox_vehicles.json`, keine Scripts. `sensor.mennekes_amtron_known_vehicles` zeigt sie samt Verbrauch je Fahrzeug. | The mapping lives in the config entry options — no `wallbox_vehicles.json`, no scripts. `sensor.mennekes_amtron_known_vehicles` shows it together with the consumption per vehicle. |
| Buttons zum Abrufen: `button.mennekes_amtron_refresh_charging_history` und `button.mennekes_amtron_refresh_system_events`. | Refresh buttons: `button.mennekes_amtron_refresh_charging_history` and `button.mennekes_amtron_refresh_system_events`. |

### Geändert / Changed

| Deutsch | English |
|---------|---------|
| Ladehistorie und Systemereignisse werden **nur auf Knopfdruck** abgerufen, dazu einmal beim Start. Vorher lief die Historie stündlich. Jeder REST-Aufruf kostet einen vollständigen Nonce- und Login-Vorgang, deshalb bringt ein Timer nichts. | Charging history and system events are fetched **on button press only**, plus once at startup. The history previously ran hourly. Every REST call costs a full nonce and login round trip, so a timer buys nothing. |
| Der Reiter Systemereignisse des mitgelieferten Dashboards zeigt die echte Ereignisliste mit Filterleiste statt eines Hinweistexts; der Konfigurations-Reiter enthält die RFID-Verwaltung. | The system events tab of the shipped dashboard shows the real event list with a filter bar instead of a placeholder note; the configuration tab contains the RFID management. |
| Der Session-Coordinator nutzt den konfigurierten API-Port; er war fest auf Port 80 verdrahtet. | The session coordinator uses the configured API port; it was hardcoded to port 80. |
| Eine Fahrzeugzuordnung lädt den Eintrag nicht mehr neu, sondern beschriftet die zwischengespeicherte Historie neu — ein Reload würde die einzige Modbus-Verbindung der Wallbox kappen. | Assigning a vehicle no longer reloads the entry but re-labels the cached history — a reload would drop the wallbox's single Modbus connection. |
| Der Options-Dialog überschreibt die Fahrzeugzuordnung nicht mehr. | The options dialog no longer overwrites the vehicle mapping. |

### Behoben / Fixed

| Deutsch | English |
|---------|---------|
| Der Pfad für die Systemereignisse war falsch: `SystemManagement/SystemEvents` liefert HTTP 404, richtig ist `SystemEvents`. Ohne `take=` gibt die Wallbox nur 100 Einträge zurück. | The system events path was wrong: `SystemManagement/SystemEvents` returns HTTP 404, the correct one is `SystemEvents`. Without `take=` the wallbox only returns 100 entries. |
| Der Level eines Ereignisses kommt aus `parsedSeverity`; das Feld `severity` meldet auf Firmware 1.5 bei jedem Eintrag `Error` und ist unbrauchbar. | The level of an event comes from `parsedSeverity`; the `severity` field reports `Error` for every entry on firmware 1.5 and is unusable. |

---

## [2.0.0] – 2026-07-31

Erste konsolidierte Version. Frühere Releases sind zurückgezogen.

*First consolidated release. Earlier releases have been withdrawn.*

### Behoben / Fixed

| Deutsch | English |
|---------|---------|
| Zählerregister werden als 32-Bit-Werte über beide Register dekodiert, High-Word zuerst. Leistung, Gesamtleistung und Spannung wurden zuvor nur aus dem High-Word gelesen und meldeten konstant `0`. | Meter registers are decoded as 32-bit values across both registers, high word first. Power, total power and voltage were previously read from the high word only and reported a constant `0`. |
| Energie, Strom und Session-Werte hatten die Wortreihenfolge vertauscht — ein Zählerstand von 990,32 kWh erschien als 477 102,095 kWh. | Energy, current and session values had their word order swapped — a meter reading of 990.32 kWh appeared as 477,102.095 kWh. |
| Registeradressen für L2 und L3 korrigiert: ein `int32` belegt zwei Register, aufeinanderfolgende Phasen liegen 2 auseinander, nicht 1. | Corrected the L2 and L3 register addresses: an `int32` spans two registers, so consecutive phases are 2 apart, not 1. |
| Fehlercodes werden als dokumentierte 4 × `uint32` aus den Registern 105–112 gelesen statt als 4 × `uint16`. | Error codes are read as the documented 4 × `uint32` from registers 105–112 instead of 4 × `uint16`. |
| Weist die Wallbox die Modbus-Sitzung ab, erscheint eine verwertbare Meldung statt eines rohen `pymodbus`-Tracebacks. | If the wallbox refuses the Modbus session, a usable message appears instead of a bare `pymodbus` traceback. |
| Der Konfigurationsdialog meldet falsche Zugangsdaten korrekt; bei HTTP 401/403 erschien vorher ein unbekannter Fehler. | The configuration dialog reports invalid credentials correctly; HTTP 401/403 previously surfaced as an unknown error. |
| Der konfigurierte API-Port wird verwendet statt fest Port 80. | The configured API port is used instead of a hardcoded port 80. |
| Blocklesungen prüfen die Registeranzahl, statt Teilergebnisse still auf `0` zu setzen. | Block reads verify the register count instead of silently zeroing partial results. |

### Hinzugefügt / Added

| Deutsch | English |
|---------|---------|
| Zwei Dashboards mit je vier Reitern werden mit der Integration ausgeliefert. `wallbox_dashboard_integration.yaml` nutzt ausschließlich Entitäten der Integration, `wallbox_dashboard.yaml` ist die Vollversion für Installationen mit YAML-Teil. | Two dashboards with four tabs each ship with the integration. `wallbox_dashboard_integration.yaml` uses only entities the integration creates; `wallbox_dashboard.yaml` is the full version for installations with the YAML part. |
| Deutsche Übersetzung des Konfigurationsdialogs samt Feldbeschreibungen. | German translation of the configuration dialog including field descriptions. |
| Dokumentierte Unterstützung für **AMTRON 4You 400/500** und **4Business 600/700** — alle nutzen denselben Modbus-TCP-Registersatz. | Documented support for **AMTRON 4You 400/500** and **4Business 600/700** — all share the same Modbus TCP register set. |
| Vollständige Modbus-Registerreferenz nach Protokollversion 1.5, inklusive Hinweis auf die nur lesbaren Register. | Complete Modbus register reference based on protocol version 1.5, including a note on the read-only registers. |
| Schritt-für-Schritt-Anleitung zum Anlegen des Dashboards in der Seitenleiste. | Step-by-step guide for adding the dashboard to the sidebar. |

### Geändert / Changed

| Deutsch | English |
|---------|---------|
| Dokumentation aufgeteilt in Schnellstart (`README.md`, `README.en.md`) und manuelle Installation (`INSTALLATION_MANUELL.md`, `INSTALLATION_MANUAL.md`), jeweils deutsch und englisch. | Documentation split into quick start (`README.md`, `README.en.md`) and manual installation (`INSTALLATION_MANUELL.md`, `INSTALLATION_MANUAL.md`), each in German and English. |
| Repository aufgeräumt: Entwicklungshilfen und interne Arbeitsnotizen werden nicht mehr veröffentlicht. | Repository cleaned up: development helpers and internal working notes are no longer published. |
| Versionierung auf **2.0.0** konsolidiert; der Integrationsname verliert den Zusatz `TEST`. | Versioning consolidated to **2.0.0**; the integration name loses its `TEST` suffix. |
| Alle Repository-Links zeigen auf `nobelp/mennekes-amtron-ha`. | All repository links point at `nobelp/mennekes-amtron-ha`. |

### Hinweis / Note

| Deutsch | English |
|---------|---------|
| Die Wallbox bedient **nur einen Modbus-TCP-Client gleichzeitig**. Eine zweite Home-Assistant-Instanz, ein paralleler YAML-`modbus:`-Block oder ein externer Energiemanager verhindern die Verbindung. | The wallbox serves **only one Modbus TCP client at a time**. A second Home Assistant instance, a parallel YAML `modbus:` block or an external energy manager will block the connection. |
| Register 124 (Verfügbarkeit) ist in Protokollversion 1.5 laut Herstellerdokumentation nur lesbar — der zugehörige Schalter kann nicht schreiben. | Register 124 (availability) is read-only in protocol version 1.5 according to the manufacturer documentation — the corresponding switch cannot write to it. |
