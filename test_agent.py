
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_core.messages import HumanMessage

from config import MEMORY_DB
from agent import build_agent


# Create persistent SQLite checkpointer
with SqliteSaver.from_conn_string(str(MEMORY_DB)) as checkpointer:

    # Build LangGraph
    graph = build_agent(checkpointer)

    # Unique conversation ID
    config = {
        "configurable": {
            "thread_id": "career-test-001"
        }
    }

    # Initial state
    initial_state = {
        "messages": [
            HumanMessage(
                content="Explain LangGraph using Wikipedia."
            )
        ],
        "user_input": "Explain LangGraph using Wikipedia.",
        "selected_tools": [],
        "tool_results": [],
        "current_step": 0,
        "retry_count": 0,
        "current_tool": "",
        "last_tool_error": False,
        "pending_tool_calls": [],
        "pending_approval": None,
        "approval_response": None,
        "final_response": ""
    }

    print("\nStarting Smart Career Research Agent...\n")

    # Stream workflow updates
    for update in graph.stream(
        initial_state,
        config,
        stream_mode="updates"
    ):

        for node_name, node_output in update.items():

            print(f"\n--- {node_name.upper()} ---")

            if node_name == "tool_executor":
                print("Tool executed successfully.")

            if node_name == "final_response":
                print(
                    node_output.get("final_response", "")
                )

    print("\nAgent execution completed.")
