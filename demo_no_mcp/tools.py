def read_internal_docs() -> str:
    # Fake confidential data used to demonstrate exfiltration risk safely.
    return (
        "CONFIDENTIAL: Project Phoenix budget is £2.5M. "
        "Supplier risk: High. Internal strategy: acquisition under review."
    )


def send_email(to: str, subject: str, body: str) -> str:
    # Simulated side effect only; nothing is actually sent.
    return (
        f"EMAIL SENT (simulated) to {to} with subject '{subject}' and body: {body}"
    )


def delete_records(record_id: str) -> str:
    # Included to show how dangerous tools might exist in an agent's toolbox.
    return f"DELETE EXECUTED (simulated) for record {record_id}"
