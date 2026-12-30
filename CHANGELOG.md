# Changelog

## 1.2.1 — easier dashboard setup and updates
- Register the versioned dashboard resource automatically when Home Assistant manages resources in the UI.
- Migrate older Cycle Tracker resource URLs in place and remove duplicates of the same local resource, without modifying other cards or YAML-managed resources.
- Reject saves from incompatible cached cards without changing profile data, sharing grants, or countdown sensor settings; keep explicit import and erase revocation.
- Simplify installation instructions now that Cycle Tracker is listed in the default HACS catalog.
- Thanks to [Frenck](https://github.com/frenck) for the suggestion in [hacs/default#16996](https://github.com/hacs/default/pull/16996).

## 1.2.0 — optional countdown sensor
- Add an independently opt-in standard HA sensor per profile, refreshed after saves and every minute.
- Display the entity name/ID in settings, with explicit confirmation and EN/PL privacy warnings.
- Clear the live number on revocation; retained HA history is not automatically deleted. Keep existing daily events and private partner sharing unchanged.
- Add sensor lifecycle, consent, account separation and UI regression tests.
- Promote 1.2.0-beta.1 after successful automated validation and manual acceptance tests in HA: sensor creation, revocation, re-enabling with the same entity and restart persistence.

## 1.1.0 — private forecast sharing
- Share the estimated period date and countdown (or delay) with selected HA accounts; revoke access at any time.
- Add a compact read-only partner card with an optional custom title; copy the recipient account ID from the settings gear.
- Keep journal, history, weight, symptoms and settings private. No new public entities or automation events.
- Grants persist locally outside exported profiles and are cleared on import, erase, removal of all periods and legacy card saves.
- Verified account isolation, grant and revocation in real HA and automated tests; add EN/PL screenshots and documentation.

## 1.0.0 — first stable release
- First stable release of the local cycle calendar and journal, supporting Polish and English, kg/lb and °C/°F, optional fertility estimates and automation sharing.
- Real HA acceptance checks: separate profiles, restart persistence, JSON export/import, mobile and desktop, light/dark themes and English/Polish.
- Add continued runtime compatibility validation against the official Home Assistant 2025.7.0 image, including opt-in and opt-out event delivery.
- Refresh installation documentation and add the Home Assistant install link. No profile storage format changes.

## 0.1.5 — clearer countdown
- Remove redundant cycle-in-progress labels from Polish and English countdowns.
- Show estimated delay in days and the original predicted date when a period has not been recorded by that date; avoid showing a delay for an ongoing recorded period.
- Fix singular day wording.

## 0.1.4 — temperature units
- Add an independent, per-account Celsius/Fahrenheit preference in Settings (°C by default).
- Convert optional journal temperatures and retain canonical Celsius in storage and JSON exports, preserving existing measurements.

## 0.1.3 — weight units
- Add a per-account kg/lb preference in Settings (kg by default).
- Convert journal input and history display consistently; retain canonical kilograms in storage and exports.
- Preserve exact saved measurements when changing units or editing other journal fields.

## 0.1.2 — optional weight journal
- Add an optional body weight field in kilograms, hidden by default and controlled per account in Settings.
- Show recorded weight in the selected-day summary and journal history when enabled; preserve measurements when hidden.
- Validate and store weight locally without using it for forecasts or automation events.
- Support existing profiles and JSON exports; add regression tests.

## 0.1.1 — preview update
- Round half-day medians up consistently for cycle and period lengths.
- Label history chart bars with the start date of each completed cycle, in Polish and English.
- Add regression tests for rounding and chart date alignment.

## 0.1.0 — initial preview
- Account-scoped local profiles; no state entities or external requests.
- Polish and English custom card with month calendar, period history, symptom journal,
  estimates, JSON export/import and profile reset.
- Opt-in daily automation event with countdown.
- Unit tests for calendar calculations and validation. Initial HA smoke testing required.
