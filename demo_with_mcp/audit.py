from __future__ import annotations

from datetime import datetime, timezone


AUDIT_LOG: list[dict] = []


def _mask_args(args: dict | None) -> dict:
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
    return list(AUDIT_LOG)


def clear_audit_log() -> None:
    AUDIT_LOG.clear()
