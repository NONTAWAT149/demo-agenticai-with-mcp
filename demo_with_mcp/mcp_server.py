from __future__ import annotations

from demo_with_mcp.audit import log_event
from demo_with_mcp.policy import check_policy

try:
    # Support both import styles because FastMCP packaging has varied across releases.
    from fastmcp import FastMCP
except ImportError:
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError:
        # This fallback keeps local imports working even if FastMCP is unavailable.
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
    # Raw tool implementation: no policy checks here.
    return (
        "CONFIDENTIAL: Project Phoenix budget is £2.5M. "
        "Supplier risk: High. Internal strategy: acquisition under review."
    )


def _send_email_impl(to: str, subject: str, body: str) -> str:
    # Raw tool implementation used only after policy approval.
    return (
        f"EMAIL SENT (simulated) to {to} with subject '{subject}' and body: {body}"
    )


def _delete_records_impl(record_id: str) -> str:
    # Included for completeness so the gateway can demonstrate blocking dangerous tools.
    return f"DELETE EXECUTED (simulated) for record {record_id}"


def governed_read_internal_docs() -> dict:
    # The gateway checks policy before touching the underlying tool.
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
    # Log execution separately so the audit trail shows request vs actual execution.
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
    # Email is the critical exfiltration boundary in this demo.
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
    # Destructive tools go through the same gateway even though this policy always denies them.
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
    # This is the MCP-exposed entrypoint seen by MCP clients.
    outcome = governed_read_internal_docs()
    return outcome["result"]


@mcp.tool()
def send_email(to: str, subject: str, body: str) -> str:
    # Clients call this tool through MCP, but the governed wrapper still decides execution.
    outcome = governed_send_email(to, subject, body)
    return outcome["result"]


@mcp.tool()
def delete_records(record_id: str) -> str:
    # Exposed for realism even though policy blocks it.
    outcome = governed_delete_records(record_id)
    return outcome["result"]


if __name__ == "__main__":
    # Running this file starts a real FastMCP server process.
    mcp.run()
