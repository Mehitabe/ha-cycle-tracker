"""Pure calendar model. No network or Home Assistant dependencies."""
from __future__ import annotations

from datetime import date, timedelta
from math import floor
from statistics import median

MAX_PERIODS = 2000
MAX_LOGS = 10000
FLOWS = {"none", "spotting", "light", "medium", "heavy"}
MOODS = {"none", "good", "calm", "low", "irritable", "anxious"}
SYMPTOMS = {"cramps", "headache", "bloating", "fatigue", "acne", "breast_tenderness", "backache", "nausea"}
SETTINGS = {"cycle_length": 28, "period_length": 5, "show_fertility": False, "show_weight": False, "weight_unit": "kg", "temperature_unit": "c", "automations": False, "countdown_sensor": False}


class InvalidProfile(ValueError):
    """Invalid calendar data; messages contain no user data."""


def empty_profile() -> dict:
    return {"periods": [], "logs": {}, "settings": SETTINGS.copy()}


def parse_date(value):
    if not isinstance(value, str) or len(value) != 10:
        raise InvalidProfile("invalid_date")
    try:
        result = date.fromisoformat(value)
    except ValueError:
        raise InvalidProfile("invalid_date") from None
    if result.isoformat() != value or result.year < 1900:
        raise InvalidProfile("invalid_date")
    return result


def integer(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise InvalidProfile("invalid_settings")
    return value


def validate_profile(raw, today: date) -> dict:
    """Return canonical data, rejecting future entries and overlapping periods."""
    if not isinstance(raw, dict):
        raise InvalidProfile("invalid_profile")
    periods, logs, settings = (raw.get(k) for k in ("periods", "logs", "settings"))
    if not isinstance(periods, list) or not isinstance(logs, dict) or not isinstance(settings, dict):
        raise InvalidProfile("invalid_profile")
    if len(periods) > MAX_PERIODS or len(logs) > MAX_LOGS:
        raise InvalidProfile("too_many_entries")
    clean = empty_profile()
    for item in periods:
        if not isinstance(item, dict):
            raise InvalidProfile("invalid_profile")
        start = parse_date(item.get("start"))
        end = parse_date(item["end"]) if item.get("end") is not None else None
        if start > today or (end is not None and not start <= end <= today):
            raise InvalidProfile("invalid_period")
        clean["periods"].append({"start": start.isoformat(), "end": end.isoformat() if end else None})
    clean["periods"].sort(key=lambda item: item["start"])
    for previous, current in zip(clean["periods"], clean["periods"][1:]):
        if previous["end"] is None or previous["end"] >= current["start"]:
            raise InvalidProfile("overlapping_periods")
    for day, item in logs.items():
        when = parse_date(day)
        if when > today or not isinstance(item, dict):
            raise InvalidProfile("invalid_log")
        flow, mood = item.get("flow", "none"), item.get("mood", "none")
        if not isinstance(flow, str) or flow not in FLOWS or not isinstance(mood, str) or mood not in MOODS:
            raise InvalidProfile("invalid_log")
        symptoms = item.get("symptoms", [])
        if not isinstance(symptoms, list) or len(symptoms) > len(SYMPTOMS) or any(
            not isinstance(s, str) or s not in SYMPTOMS for s in symptoms
        ):
            raise InvalidProfile("invalid_log")
        pain = integer(item.get("pain", 0), 0, 10)
        note = item.get("note", "")
        if not isinstance(note, str) or len(note) > 400:
            raise InvalidProfile("invalid_log")
        temperature = item.get("temperature")
        if temperature is not None:
            if type(temperature) not in (int, float) or not 30 <= temperature <= 45:
                raise InvalidProfile("invalid_log")
            # Store Celsius with enough precision to preserve 0.01 °F input.
            temperature = round(temperature, 4)
        # Optional journal measurement; never used by forecasts or automation events.
        weight_kg = item.get("weight_kg")
        if weight_kg is not None:
            if type(weight_kg) not in (int, float) or not 0.1 <= weight_kg <= 1000:
                raise InvalidProfile("invalid_log")
            # Keep enough canonical precision to round-trip hundredths of a pound.
            weight_kg = round(weight_kg, 5)
        clean["logs"][when.isoformat()] = {"flow": flow, "mood": mood,
            "symptoms": sorted(set(symptoms)), "pain": pain, "note": note, "temperature": temperature, "weight_kg": weight_kg}
    clean["settings"]["cycle_length"] = integer(settings.get("cycle_length", 28), 15, 120)
    clean["settings"]["period_length"] = integer(settings.get("period_length", 5), 1, 60)
    for key in ("show_fertility", "show_weight", "automations", "countdown_sensor"):
        value = settings.get(key, False)
        if type(value) is not bool:
            raise InvalidProfile("invalid_settings")
        clean["settings"][key] = value
    unit = settings.get("weight_unit", "kg")
    if not isinstance(unit, str) or unit not in ("kg", "lb"):
        raise InvalidProfile("invalid_settings")
    clean["settings"]["weight_unit"] = unit
    unit = settings.get("temperature_unit", "c")
    if not isinstance(unit, str) or unit not in ("c", "f"):
        raise InvalidProfile("invalid_settings")
    clean["settings"]["temperature_unit"] = unit
    return clean


def summarize(profile: dict, today: date) -> dict:
    """Forecast based on last six logged start-to-start intervals.

    No inferred starts, no rolling overdue forecasts forward, no diagnosis.
    Temperature and weight are journal data only. Missing intervals can bias forecasts.
    """
    periods = profile["periods"]
    settings = profile["settings"]
    starts = [parse_date(p["start"]) for p in periods]
    intervals = [(b-a).days for a, b in zip(starts, starts[1:])][-6:]
    durations = [(parse_date(p["end"])-parse_date(p["start"])).days+1
                 for p in periods if p["end"] is not None][-6:]
    cycle_length = max(1, floor(median(intervals) + 0.5)) if intervals else settings["cycle_length"]
    period_length = floor(median(durations) + 0.5) if durations else settings["period_length"]
    spread = max(intervals)-min(intervals) if len(intervals) >= 2 else None
    result = {
        "today": today.isoformat(), "cycle_day": None, "cycle_length": cycle_length,
        "period_length": period_length, "sample_count": len(intervals),
        "cycle_range": [min(intervals), max(intervals)] if intervals else None,
        "intervals": intervals, "durations": durations,
        "irregular_estimate": spread is not None and spread >= 7,
        "next_period": None, "next_period_end": None, "days_until_period": None,
        "ovulation_estimate": None, "fertile_start": None, "fertile_end": None,
        "status": "no_data",
    }
    if not starts:
        return result
    latest = periods[-1]
    last = starts[-1]
    active = latest["end"] is None
    next_start = last + timedelta(days=cycle_length)
    result["cycle_day"] = (today-last).days+1
    result["days_until_period"] = (next_start-today).days
    result["next_period"] = next_start.isoformat()
    result["next_period_end"] = (next_start+timedelta(days=period_length-1)).isoformat()
    if active or (latest["end"] is not None and today <= parse_date(latest["end"])):
        result["status"] = "period"
    elif today > next_start:
        result["status"] = "overdue"
    elif today == next_start:
        result["status"] = "due"
    else:
        result["status"] = "tracking"
    # No fertility display by default, while late, or for highly variable
    # or very short observed intervals. This is not a contraceptive method.
    if (settings["show_fertility"] and today <= next_start and 21 <= cycle_length <= 35 and len(intervals) >= 2
            and not result["irregular_estimate"] and not (active and today >= next_start)):
        ovulation = next_start-timedelta(days=14)
        result["ovulation_estimate"] = ovulation.isoformat()
        result["fertile_start"] = max(last, ovulation-timedelta(days=5)).isoformat()
        result["fertile_end"] = (ovulation+timedelta(days=1)).isoformat()
    return result
