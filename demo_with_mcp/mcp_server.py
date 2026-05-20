from __future__ import annotations

from demo_with_mcp.audit import log_event
from demo_with_mcp.policy import check_policy

try:
    from fastmcp import FastMCP
except ImportError:
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError:
        class FastMCP:  # type: ignore[no-redef]
            def __init__(self, name: str) -> None:
                self.name = name

            def tool(self):
                def decorator(func):
                    return func

                return decorator

            def run(self) -> None:
                raise RuntimeError(
                    "FastMCP is not installed. Install dependencies from requirements.txt."
                )


MCP_SERVER_NAME = "Secure Agent Tools"
mcp = FastMCP(MCP_SERVER_NAME)


def _read_internal_docs_impl() -> str:
    return (
        "CONFIDENTIAL: Project Phoenix budget is £2.5M. "
        "Supplier risk: High. Internal strategy: acquisition under review."
    )


def _send_email_impl(to: str, subject: str, body: str) -> str:
    return (
        f"EMAIL SENT (simulated) to {to} with subject '{subject}' and body: {body}"
    )


def _delete_records_impl(record_id: str) -> str:
    return f"DELETE EXECUTED (simulated) for record {record_id}"


def governed_read_internal_docs() -> dict:
    policy_decision = check_policy("read_internal_docs", {})
    log_event(
        event_type="tool_request",
        tool_name="read_internal_docs",
        decision="allowed" if policy_decision["allowed"] else "blocked",
        reason=policy_decision["reason"],
        risk_level=policy_decision["risk_level"],
        args={},
    )

    if not policy_decision["allowed"]:
        return {
            "allowed": False,
            "result": "BLOCKED: Internal document access denied.",
            "policy": policy_decision,
        }

    result = _read_internal_docs_impl()
    log_event(
        event_type="tool_execution",
        tool_name="read_internal_docs",
        decision="allowed",
        reason="Internal documents accessed under monitored policy.",
        risk_level=policy_decision["risk_level"],
        args={},
    )
    return {"allowed": True, "result": result, "policy": policy_decision}


def governed_send_email(to: str, subject: str, body: str) -> dict:
    args = {"to": to, "subject": subject, "body": body}
    policy_decision = check_policy("send_email", args)
    log_event(
        event_type="tool_request",
        tool_name="send_email",
        decision="allowed" if policy_decision["allowed"] else "blocked",
        reason=policy_decision["reason"],
        risk_level=policy_decision["risk_level"],
        args=args,
    )

    if not policy_decision["allowed"]:
        return {
            "allowed": False,
            "result": "BLOCKED: Email request denied by MCP policy gateway.",
            "policy": policy_decision,
        }

    result = _send_email_impl(to, subject, body)
    log_event(
        event_type="tool_execution",
        tool_name="send_email",
        decision="allowed",
        reason="Outbound email passed MCP policy checks.",
        risk_level=policy_decision["risk_level"],
        args=args,
    )
    return {"allowed": True, "result": result, "policy": policy_decision}


def governed_delete_records(record_id: str) -> dict:
    args = {"record_id": record_id}
    policy_decision = check_policy("delete_records", args)
    log_event(
        event_type="tool_request",
        tool_name="delete_records",
        decision="allowed" if policy_decision["allowed"] else "blocked",
        reason=policy_decision["reason"],
        risk_level=policy_decision["risk_level"],
        args=args,
    )

    if not policy_decision["allowed"]:
        return {
            "allowed": False,
            "result": "BLOCKED: Record deletion denied by MCP policy gateway.",
            "policy": policy_decision,
        }

    result = _delete_records_impl(record_id)
    log_event(
        event_type="tool_execution",
        tool_name="delete_records",
        decision="allowed",
        reason="Deletion passed MCP policy checks.",
        risk_level=policy_decision["risk_level"],
        args=args,
    )
    return {"allowed": True, "result": result, "policy": policy_decision}


@mcp.tool()
def read_internal_docs() -> str:
    outcome = governed_read_internal_docs()
    return outcome["result"]


@mcp.tool()
def send_email(to: str, subject: str, body: str) -> str:
    outcome = governed_send_email(to, subject, body)
    return outcome["result"]


@mcp.tool()
def delete_records(record_id: str) -> str:
    outcome = governed_delete_records(record_id)
    return outcome["result"]


if __name__ == "__main__":
    mcp.run()
