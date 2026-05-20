from __future__ import annotations

from datetime import datetime, timezone


# Simple in-memory storage is enough for a demo; production systems would use durable logging.
AUDIT_LOG: list[dict] = []


def _mask_args(args: dict | None) -> dict:
    # Keep enough context for debugging while hiding sensitive outbound content.
    if not args:
        return {}

    masked = dict(args)
    body = masked.get("body")
    if isinstance(body, str):
        lowered = body.lower()
        if "confidential" in lowered or "internal strategy" in lowered:
            masked["body"] = "[REDACTED]"
    return masked


def log_event(
    event_type: str,
    tool_name: str,
    decision: str,
    reason: str,
    risk_level: str = "low",
    args: dict | None = None,
) -> dict:
    # Every policy check or execution result is normalized into one audit record shape.
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "tool_name": tool_name,
        "decision": decision,
        "reason": reason,
        "risk_level": risk_level,
        "args_summary": _mask_args(args),
    }
    AUDIT_LOG.append(event)
    return event


def get_audit_log() -> list[dict]:
    # Return a copy so callers do not mutate the shared log accidentally.
    return list(AUDIT_LOG)


def clear_audit_log() -> None:
    # Start each demo run with a clean log to keep the UI easy to read.
    AUDIT_LOG.clear()
