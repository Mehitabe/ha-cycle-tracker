# Cycle Tracker for Home Assistant

A local, private-by-default menstrual cycle calendar and journal. Built for the Home Assistant community, maintained by [Mehitabe](https://github.com/Mehitabe).

**New in 1.2.1: automatic dashboard card registration and updates.** The card's versioned resource is managed for you in UI-managed dashboards. The optional countdown sensor remains disabled by default; enable it only if you want to make the estimate available in HA. You can also share your forecast privately with a selected partner or trusted HA account. Your journal and cycle history remain private.

[![Add Cycle Tracker to Home Assistant](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Mehitabe&repository=ha-cycle-tracker&category=integration)

[Polska instrukcja 🇵🇱](docs/README_PL.md) · [Publication checklist](docs/PUBLISH_PL.md) · [Security and privacy](SECURITY.md)

[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=000000)](https://buymeacoffee.com/mehitabe)

If you enjoy Cycle Tracker, you can support its continued development with a coffee. Thank you! ♡

## Screenshots

A preview of the actual dashboard card with fictional sample data in a dark Home Assistant theme. The English example uses US pounds (lb) and Fahrenheit (°F); the Polish example uses kilograms (kg) and Celsius (°C). Click a screenshot to enlarge it.

**New: compact shared forecast card** — add a read-only countdown to a trusted person’s dashboard, with a custom title and a settings gear.

[![Shared period forecast (fictional data)](docs/screenshots/shared-en.webp)](docs/screenshots/shared-en.webp)

| Calendar | Cycle history | Daily journal (lb) | Settings |
| :---: | :---: | :---: | :---: |
| [![Cycle calendar](docs/screenshots/calendar-en.webp)](docs/screenshots/calendar-en.webp) | [![Cycle history and length chart](docs/screenshots/history-en.webp)](docs/screenshots/history-en.webp) | [![Daily symptom journal](docs/screenshots/journal-en.webp)](docs/screenshots/journal-en.webp) | [![Weight unit settings](docs/screenshots/settings-en.webp)](docs/screenshots/settings-en.webp) |

## Features

- Monthly calendar, recorded periods, countdown, estimated delay if the predicted date has passed, cycle day, period history, recent cycle-length chart.
- Click a day to log flow, mood, pain, symptoms, temperature (°C or °F), optional weight (kg or lb, off by default) and notes.
- Add/edit/delete period ranges and ongoing periods; edit/delete daily logs.
- Optional calendar-based fertility estimate. Estimates are not medical advice, ovulation confirmation or contraception.
- Separate local profiles per authenticated HA user; Polish and English card content; adapts to HA light/dark theme.
- JSON export, import and profile reset.
- Opt-in sharing of the estimated next period date and countdown with individually selected HA accounts, including a compact partner dashboard card with a customizable title and revocable access.
- Opt-in countdown sensor for ordinary HA dashboards and automations; no sensor is created until enabled.
- Opt-in automation event at 00:01 in Home Assistant's local time zone.
- No external dependencies beyond Home Assistant, no cloud services, no telemetry.

## Install

Minimum supported version: Home Assistant 2025.7.0 (automated runtime smoke test with the official HA image). Home Assistant 2026.11+ uses Marketplace rather than the older HACS front end.

### Manual installation

1. Copy the full `custom_components/cycle_tracker/` directory into Home Assistant's configuration directory (typically `/config/custom_components/cycle_tracker/`).
2. Restart Home Assistant.
3. Go to Settings → Devices & services → Add integration → search for **Cycle Tracker** and complete setup.
4. Refresh your dashboard page. Cycle Tracker automatically registers its versioned JavaScript module in UI-managed resources and updates it on HA startup after an upgrade.
5. Edit a dashboard → Add card → search for **Cycle Tracker**. You can also choose Manual and enter:

```yaml
type: custom:cycle-tracker-card
```

For YAML-managed dashboard resources (only if you already manage resources in YAML), add this to your existing resource list using the installed version:

```yaml
lovelace:
  resources:
    - url: /cycle_tracker/card.js?v=1.2.1
      type: module
```

YAML-managed resources are never modified automatically; update the version in the URL after upgrading. If automatic registration fails in UI-managed mode, go to Settings → Dashboards → menu (⋮) → Resources (enable advanced mode if needed) and add or update the URL above as a JavaScript module. After an upgrade, reload any already-open dashboard or app view; a stale card cannot save changes until refreshed.

### HACS / Marketplace

[Open in your Home Assistant](https://my.home-assistant.io/redirect/hacs_repository/?owner=Mehitabe&repository=ha-cycle-tracker&category=integration) or search for **Cycle Tracker** in the default HACS catalog. Install the latest release, restart HA and follow steps 3–5 above. If your catalog has not refreshed yet, you can still add the repository manually as an **Integration**.

## Using the card

1. Tap **Log period** and supply the first and last day (inclusive), or mark it ongoing. To end an ongoing period tap the recorded day and choose End period, or edit the last day manually.
2. Tap any day up to today to open its journal. Choose **Temperature unit** (°C or °F) in Settings. Existing temperatures are converted for journal display; JSON exports always retain the temperature in Celsius. The temperature remains optional and does not affect predictions or automation events.
3. The History tab lets you correct or remove recorded periods and reopen recent journal entries. Any earlier journal is accessible via the calendar.
4. To record weight, turn on **Show weight in the journal** under Settings and save. Choose **Weight unit** (kg or US pounds, lb) in Settings. Existing measurements are converted for display automatically; JSON exports retain canonical weight_kg values regardless of the chosen unit. Turning it off hides the field and old measurements without deleting them; they remain in private JSON exports. Weight is not used for forecasts or automation events.
5. Set an initial cycle/period length under Settings; once history exists, estimates use the median of up to six recent start-to-start intervals and closed period durations, respectively.
6. Enable the optional fertile window only if desired. It is hidden before two intervals are available, after a missed estimated period date, when the recent range varies by seven or more days, or for median cycle lengths outside 21–35 days. Ovulation is estimated as 14 days before the predicted period. The narrow displayed window is only a visualization of that estimate, not the full possible fertility interval. Temperature and symptoms do not affect predictions.

Missing logged periods or irregular cycles can skew all calculations. A missed prediction does not roll forward to an invented cycle. The app does not diagnose any condition. [NHS background on cycle timing](https://www.nhs.uk/conditions/periods/fertility-in-the-menstrual-cycle/).

## Privacy and automations

The full profile is tied to the **signed-in Home Assistant account**. The server derives the owner ID from the authenticated WebSocket: the caller cannot read or edit another full profile. No public entities, external requests or automation events are emitted by default. Storage in `.storage/cycle_tracker.profiles` is local and private-permissions, not application-encrypted; server administrators, backups and shared logins can still expose the data. Use a personal HA account. JSON exports contain intimate data: keep them private.

### Share the forecast with another HA account

1. On the recipient's account, open Cycle Tracker → Settings and copy **Your HA account ID**. It is an identifier, not a password; share it with the person who wants to grant forecast access.
2. On the owner's own account, open Settings → **Share forecast with another HA user**, paste the recipient's ID and confirm **Share forecast**. At least one period must be recorded before granting access.
3. The recipient sees **Shared forecasts** on the Calendar tab; the card refreshes approximately once a minute when not editing. Alternatively, add a compact, read-only card to a dashboard:

```yaml
type: custom:cycle-tracker-card
view: shared
title: Partner’s cycle
```

The optional `title` sets the card heading. In the compact view, open the settings gear to copy your account ID. Sender names are shown when more than one forecast is shared.

Each grant is explicit and applies only to the selected authenticated HA account. The recipient sees only the estimated next period date and number of days (or estimated delay), along with the owner’s HA display name where needed to distinguish forecasts. They cannot read the owner's calendar, journal, weight, symptoms, history, settings, or edit the owner's data. The feature does not create public entities or emit automation events. In Settings, **Revoke access** removes a grant on the server immediately; a viewing card removes it on refresh (up to approximately one minute while connected and not editing). A recipient could retain information previously seen. Importing JSON, erasing a profile, or removing all recorded periods revokes outgoing grants. Grants are stored outside the portable profile and are not exported. An incompatible cached frontend is prevented from saving, so existing grants and sensor consent are not changed. Reload the dashboard page after updating. No HA accounts are listed globally by the integration.

### Optional countdown sensor (1.2.0)

In the Cycle Tracker card, open **Settings**, enable **Create a countdown sensor in Home Assistant**, confirm the privacy warning and save. In HA, go to **Settings → Devices & services → Entities** and search for the sensor name shown in the card (e.g. `Cycle Tracker days until period abc12345`). Its entity ID is shown after registration/refresh; you can rename it in HA.

It is a standard numeric sensor, separate from the event option and partner card. The value is days until the predicted period, 0 on the predicted day and negative for an estimated delay. With no prediction or a recorded period continuing beyond the prediction, the value is unknown. It refreshes when your profile is saved and at least once per minute while HA runs (including at the next local day). You can use a numeric-state trigger, state condition, or template; for example, a state trigger from any value to `2` for a reminder two days before the estimated period.

**Privacy:** the sensor is off by default, including for existing profiles. Other HA users, automations, the recorder, logs, backups and external services connected to HA may be able to access it. Only the countdown value is published, not the journal or HA account name. An opaque profile suffix distinguishes multiple opted-in profiles. Disabling the option clears the live numeric value (the registered sensor may remain unavailable); it does not erase previously recorded data or restore exclusive access to copies already shared. Imports and profile erasure disable the sensor; you must opt in again. Incompatible cached card saves are rejected without changing your settings. Partner sharing remains separate.

### Automation events

For optional HA automation, enable sharing in Settings. Copy the displayed profile ID. At **00:01** HA local time the integration emits a `cycle_tracker_update` event (if HA is running). The event contains only `profile_id` and `days_until_period`; it can nevertheless reveal sensitive information and may be logged. Example automation:

```yaml
alias: Cycle reminder (private phone)
triggers:
  - trigger: event
    event_type: cycle_tracker_update
    event_data:
      profile_id: REPLACE_WITH_YOUR_PROFILE_ID
      days_until_period: 2
actions:
  - action: notify.mobile_app_your_phone
    data:
      title: "Reminder"
      message: "Check your personal calendar."
mode: single
```

Replace the ID and notify action with yours. Turn sharing off at any time. Previously delivered notifications and recorded events are not automatically deleted. The event does not require the countdown sensor to be enabled.

See [SECURITY.md](SECURITY.md) for removal and reporting. Removing the integration retains profiles so reinstalling does not cause data loss. For permanent erasure, use **Erase profile** in the card first; backups may still hold data.

## Development

```sh
python -m unittest discover -s tests -v
python -m compileall -q custom_components
node --check custom_components/cycle_tracker/frontend/cycle-tracker-card.js
node tests/frontend_smoke.cjs
```

Optional browser smoke test with Playwright and Chromium: `python tests/browser_smoke.py`. It uses fictional dates and a mocked backend, not a live Home Assistant instance. The local browser preview is `docs/demo.html`; open it with the repository directory intact. The demo uses only fictitious data in memory and resets on reload.

Regenerate the documentation screenshots with `python docs/generate_screenshots.py` (Playwright, Chromium and Pillow required), or use the Documentation screenshots workflow. All previews use fictional data.

The Home Assistant runtime compatibility workflow tests the declared minimum version against the official HA image: account separation, persistent storage, HTTP/WebSocket registration, daily timer registration, explicit opt-in/opt-out event delivery and sensor registration, value refresh and revocation. The timer callback is invoked directly in the test. Before each release, verify all workflows and re-run the relevant acceptance checks in [docs/PUBLISH_PL.md](docs/PUBLISH_PL.md).

Contributions and feature ideas are welcome in [Discussions](https://github.com/Mehitabe/ha-cycle-tracker/discussions); never attach actual health records or private HA logs to issues.

## License

MIT. This is an independent, community-developed project for Home Assistant.
