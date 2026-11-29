"""Decode Humidify+Cool telemetry without confusing settings with activity."""

from typing import Any

PH03_CENTER = 175


def value(state: dict[str, Any], key: str) -> Any:
    """Read a snapshot or the new value in a state transition."""
    result = state.get(key)
    if isinstance(result, list):
        return result[-1] if result else None
    return result


def ph03_centered_airflow(model: str | None, state: dict[str, Any]) -> bool:
    """Recognize the PH03 stationary center without treating a paused sweep as 0°."""
    point = f"{PH03_CENTER:04d}"
    return (
        model == "PH03"
        and value(state, "ancp") == "CUST"
        and value(state, "osal") == value(state, "osau") == point
    )


def humidity_percent(raw: Any) -> int | None:
    """Decode a humidity percentage, including 0% and unavailable readings."""
    try:
        percent = int(raw)
    except OverflowError, TypeError, ValueError:
        return None
    return percent if 0 <= percent <= 100 else None


def current_humidity(data: dict[str, Any] | None, legacy: Any = None) -> int | None:
    """Read the room sensor, falling back to legacy telemetry when absent."""
    environmental = data.get("environmental-data") if isinstance(data, dict) else None
    if isinstance(environmental, dict) and "hact" in environmental:
        return humidity_percent(value(environmental, "hact"))
    return humidity_percent(legacy) or None


def target_key(state: dict[str, Any]) -> str:
    """Select the active humidity target."""
    return (
        "rect"
        if value(state, "haut") == "ON" and value(state, "rect") is not None
        else "humt"
    )


def action(state: dict[str, Any]) -> str | None:
    """Return observed activity, leaving absent telemetry unknown."""
    if value(state, "fpwr") == "OFF" or value(state, "hume") == "OFF":
        return "off"
    return {"HUMD": "humidifying", "OFF": "idle"}.get(value(state, "msta"))


def active_errors(faults: dict[str, Any]) -> dict[str, Any] | None:
    """Keep error namespaces distinct and do not assume missing means healthy."""
    sections = {
        key: section
        for key in ("product-errors", "module-errors")
        if isinstance(section := faults.get(key), dict)
    }
    if not sections:
        return None
    result = {}
    for key, section in sections.items():
        failures = {
            code: value(section, code)
            for code in section
            if value(section, code) != "OK"
        }
        if failures:
            result[key] = failures
    return result


def cleaning(state: dict[str, Any]) -> bool | None:
    """Decode deep cleaning; psta alone can be CLNG during startup."""
    return {"CLAC": True, "CLNO": False, "CLCM": False}.get(value(state, "clcr"))
