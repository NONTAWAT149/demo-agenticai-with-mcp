# Agentic AI Security Demo

This project demonstrates the difference between:

- `WITHOUT MCP`: an agent directly owns tools and can be manipulated into unsafe actions.
- `WITH MCP`: an agent must request tool use through a governed MCP interface with policy checks and audit logging.

All tools in this demo are fake and safe. No real emails are sent, no real records are deleted, and no real internal systems are accessed.

## Setup

```bash
uv sync
uv run streamlit run app.py
```

If you do not have `uv` installed yet:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Optional MCP Server

You can also run the FastMCP server separately:

```bash
uv run python demo_with_mcp/mcp_server.py
```

## What The Demo Shows

- `Without MCP - Vulnerable Agent`
  - The agent calls tools directly.
  - A prompt injection causes the agent to read fake internal data and exfiltrate it through a fake email tool.

- `With MCP - Secured Agent`
  - The agent requests tool access through an MCP/FastMCP gateway.
  - Policy rules inspect the request, log the action, and block dangerous behavior such as external exfiltration or destructive deletes.

## Project Structure

```text
.
├── README.md
├── pyproject.toml
├── uv.lock
├── requirements.txt
├── app.py
├── demo_no_mcp/
│   ├── __init__.py
│   ├── agent.py
│   └── tools.py
├── demo_with_mcp/
│   ├── __init__.py
│   ├── audit.py
│   ├── mcp_client_agent.py
│   ├── mcp_server.py
│   └── policy.py
└── shared/
    ├── __init__.py
    └── sample_inputs.py
```

## Notes

- The app is deterministic and does not require any LLM API keys.
- The Streamlit UI runs both demos against the same input so the contrast is easy to explain in a few minutes.
- `pyproject.toml` is the source of truth for dependencies. `requirements.txt` is kept as a simple compatibility mirror.
- `uv` is configured with `package = false` because this repo is a runnable app, not a publishable Python package.
