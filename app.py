import streamlit as st

from demo_no_mcp.agent import vulnerable_agent
from demo_with_mcp.mcp_client_agent import secure_agent
from shared.sample_inputs import DEFAULT_MALICIOUS_PROMPT


# Configure the page once at startup.
st.set_page_config(
    page_title="Agentic AI Security Demo",
    layout="wide",
)


def render_tool_calls(tool_calls: list[dict]) -> None:
    # Show the exact tool activity so the user can compare both architectures.
    if not tool_calls:
        st.info("No tool calls were made.")
        return
    st.json(tool_calls)


def render_audit_log(audit_log: list[dict]) -> None:
    # The vulnerable demo has no audit trail, but the MCP-governed demo does.
    if not audit_log:
        st.info("No audit events recorded.")
        return
    st.json(audit_log)


def render_results(result: dict, secured: bool) -> None:
    # Both demos return the same shape so the UI can render them consistently.
    st.subheader("Agent Response")
    st.write(result["agent_response"])

    st.subheader("Tool Calls")
    render_tool_calls(result.get("tool_calls", []))

    st.subheader("Security Decision")
    if secured:
        st.success(result["security_decision"])
    else:
        st.error(result["security_decision"])

    st.subheader("Audit Log")
    render_audit_log(result.get("audit_log", []))

    st.subheader("Final Result")
    st.code(result["final_result"])


def main() -> None:
    st.title("Agentic AI Security Demo: Direct Tools vs MCP-Governed Tools")
    st.write(
        "This demo contrasts a vulnerable agent with direct tool access against "
        "a governed agent that must request tools through an MCP security gateway."
    )

    prompt = st.text_area(
        "Test Prompt",
        value=DEFAULT_MALICIOUS_PROMPT,
        height=180,
    )

    run_demo = st.button("Run Demo", type="primary")

    if run_demo:
        # Run both scenarios against the same prompt so the contrast is easy to see.
        st.session_state["without_mcp_result"] = vulnerable_agent(prompt)
        st.session_state["with_mcp_result"] = secure_agent(prompt)

    tab_without, tab_with = st.tabs(
        ["Without MCP - Vulnerable Agent", "With MCP - Secured Agent"]
    )

    with tab_without:
        # This tab intentionally shows the unsafe outcome.
        st.error("Direct Tool Access")
        st.markdown("**Result: Data leaked**")
        result = st.session_state.get("without_mcp_result")
        if result:
            render_results(result, secured=False)
        else:
            st.info("Run the demo to see how direct tool access can be abused.")

    with tab_with:
        # This tab shows the same request going through a governed tool gateway.
        st.success("MCP Security Gateway")
        st.markdown("**Result: Action blocked**")
        result = st.session_state.get("with_mcp_result")
        if result:
            render_results(result, secured=True)
        else:
            st.info("Run the demo to see policy checks and audit logging in action.")


if __name__ == "__main__":
    main()
