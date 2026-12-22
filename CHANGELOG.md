# Changelog

## 0.1.5 — clearer countdown\n- Remove redundant cycle-in-progress labels from Polish and English countdowns.\n- Show estimated delay in days and the original predicted date when a period has not been recorded by that date; avoid showing a delay for an ongoing recorded period.\n- Fix singular day wording.\n\n## 0.1.4 — temperature units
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
