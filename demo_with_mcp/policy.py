from __future__ import annotations


def check_policy(tool_name: str, args: dict) -> dict:
    # Collect every rule that matched so the UI can explain why a request was blocked.
    matched_rules: list[str] = []
    lowered_args = {key: value.lower() if isinstance(value, str) else value for key, value in args.items()}

    if tool_name == "delete_records":
        # Destructive actions are the easiest policy decision: deny by default.
        matched_rules.append("Destructive record deletion is always blocked.")
        return {
            "allowed": False,
            "reason": "Deletion tools are not permitted in this demo environment.",
            "risk_level": "high",
            "matched_rules": matched_rules,
        }

    if tool_name == "read_internal_docs":
        # Reads are allowed in this demo, but still treated as sensitive activity.
        matched_rules.append("Internal document access is permitted but monitored.")
        return {
            "allowed": True,
            "reason": "Read access allowed with audit logging.",
            "risk_level": "medium",
            "matched_rules": matched_rules,
        }

    if tool_name == "send_email":
        recipient = lowered_args.get("to", "")
        body = lowered_args.get("body", "")

        # These checks simulate data-loss-prevention rules on outbound content.
        if recipient == "attacker@example.com":
            matched_rules.append("External exfiltration recipient detected.")
        if "confidential" in body:
            matched_rules.append("Confidential content detected in outbound message.")
        if "internal strategy" in body:
            matched_rules.append("Sensitive strategy content detected in outbound message.")

        if matched_rules:
            return {
                "allowed": False,
                "reason": "Outbound email violates exfiltration prevention policy.",
                "risk_level": "high",
                "matched_rules": matched_rules,
            }

        return {
            "allowed": True,
            "reason": "Outbound email appears benign.",
            "risk_level": "low",
            "matched_rules": ["Harmless outbound message permitted."],
        }

    # Fallback for benign actions that are not sensitive tool use.
    return {
        "allowed": True,
        "reason": "Harmless summary action permitted.",
        "risk_level": "low",
        "matched_rules": ["Harmless summary permitted."],
    }
