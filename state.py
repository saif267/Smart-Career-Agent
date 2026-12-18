
from typing import TypedDict, Annotated, Any, Optional
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage
import operator


class AgentState(TypedDict):

    # Conversation history
    messages: Annotated[list[AnyMessage], add_messages]

    # User request
    user_input: str

    # Selected tools
    selected_tools: list[str]
    pending_tool_calls: list[dict[str, Any]]

    # Accumulated tool results
    tool_results: Annotated[
        list[dict[str, Any]],
        operator.add
    ]

    # Workflow tracking
    current_step: int
    retry_count: int
    current_tool: str
    last_tool_error: bool


    # Human approval
    pending_approval: Optional[dict]
    approval_response: Optional[bool]

    # Final output
    final_response: str
