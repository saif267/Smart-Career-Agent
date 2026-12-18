
import json

from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import tool

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from config import GROQ_API_KEY, MODEL_NAME, TEMPERATURE
from prompts import SYSTEM_MESSAGE
from state import AgentState

# Import research tools
from tools import (
    tavily_search,
    wikipedia_search,
    safe_calculate,
    get_datetime,
    career_skill_analyzer,
)

# Import Notes Manager functions
from notes_manager import (
    save_note as db_save_note,
    list_notes as db_list_notes,
    search_notes as db_search_notes,
    delete_note as db_delete_note,
)


# ==========================================
# 1. INITIALIZE GROQ MODEL
# ==========================================

llm = ChatGroq(
    model=MODEL_NAME,
    temperature=TEMPERATURE,
    api_key=GROQ_API_KEY
)


# ==========================================
# 2. DEFINE TOOL FUNCTIONS
# ==========================================

@tool("tavily_search")
def tavily_search_tool(query: str):
    """Search the internet for latest news, updates and information."""
    return tavily_search(query)


@tool("wikipedia_search")
def wikipedia_search_tool(query: str):
    """Find background knowledge and explanations from Wikipedia."""
    return wikipedia_search(query)


@tool("calculator")
def calculator_tool(expression: str):
    """Perform safe mathematical calculations without eval."""
    return safe_calculate(expression)


@tool("date_time")
def date_time_tool(timezone: str = "Asia/Karachi"):
    """Get the current date, time and weekday for a timezone."""
    return get_datetime(timezone)


@tool("career_skill_analyzer")
def career_skill_analyzer_tool(domain: str):
    """Recommend important skills for a software career domain."""
    return career_skill_analyzer(domain)


@tool("save_note")
def save_note_tool(title: str, content: str):
    """Save a note. The graph requires user approval first."""
    return db_save_note(title, content, approved=True)


@tool("list_notes")
def list_notes_tool():
    """List all notes stored in the Notes Manager."""
    return db_list_notes()


@tool("search_notes")
def search_notes_tool(keyword: str):
    """Search saved notes using a keyword."""
    return db_search_notes(keyword)


@tool("delete_note")
def delete_note_tool(note_id: int):
    """Delete a note. The graph requires user approval first."""
    return db_delete_note(note_id, approved=True)


# All available tools
TOOLS = [
    tavily_search_tool,
    wikipedia_search_tool,
    calculator_tool,
    date_time_tool,
    career_skill_analyzer_tool,
    save_note_tool,
    list_notes_tool,
    search_notes_tool,
    delete_note_tool,
]

# Map tool names to their functions
TOOL_MAP = {
    item.name: item for item in TOOLS
}

# Bind tools to the model
llm_with_tools = llm.bind_tools(TOOLS)

# Tools that require human approval
APPROVAL_REQUIRED = {
    "save_note",
    "delete_note"
}

MAX_RETRIES = 2


# ==========================================
# 3. AGENT NODE
# ==========================================

def agent_node(state: AgentState):

    print("\n[AGENT] Thinking and selecting the next action...")

    messages = [
        SystemMessage(content=SYSTEM_MESSAGE),
        *state["messages"]
    ]

    try:

        response = llm_with_tools.invoke(messages)

        tool_calls = response.tool_calls or []

        pending_approval = None

        if tool_calls:

            first_call = tool_calls[0]

            if first_call["name"] in APPROVAL_REQUIRED:

                pending_approval = {
                    "tool": first_call["name"],
                    "arguments": first_call["args"]
                }

        return {
            "messages": [response],
            "pending_tool_calls": tool_calls,
            "pending_approval": pending_approval,
            "approval_response": None
        }

    except Exception as e:

        print(f"[AGENT ERROR] {e}")

        from langchain_core.messages import AIMessage

        return {
            "messages": [
                AIMessage(
                    content=f"I encountered an LLM error: {str(e)}"
                )
            ],
            "pending_tool_calls": [],
            "final_response": f"Agent error: {str(e)}"
        }


# ==========================================
# 4. CONDITIONAL ROUTING AFTER AGENT
# ==========================================

def route_after_agent(state: AgentState):

    pending = state.get("pending_tool_calls", [])

    if not pending:
        return "final_response"

    next_tool = pending[0]["name"]

    if next_tool in APPROVAL_REQUIRED:
        return "approval"

    return "tool_executor"


# ==========================================
# 5. HUMAN APPROVAL NODE
# ==========================================

def approval_node(state: AgentState):

    request = state.get("pending_approval")

    if not request:
        return {
            "approval_response": False
        }

    print("\n[APPROVAL] Waiting for user permission...")

    # Pause graph execution until the user responds.
    decision = interrupt({
        "type": "note_approval",
        "message": "The agent wants to modify your notes.",
        "operation": request["tool"],
        "arguments": request["arguments"]
    })

    # Accept either a boolean or a dictionary.
    if isinstance(decision, dict):
        approved = decision.get("approved") is True
    else:
        approved = decision is True

    return {
        "approval_response": approved
    }


# ==========================================
# 6. TOOL EXECUTOR NODE
# ==========================================

def tool_executor(state: AgentState):

    pending = state.get("pending_tool_calls", [])

    if not pending:
        return {}

    # Execute one requested tool at a time.
    call = pending[0]

    tool_name = call["name"]
    arguments = call["args"]
    tool_call_id = call["id"]

    remaining_calls = pending[1:]

    print(f"\n[TOOL RUNNING] {tool_name}")
    print(f"[TOOL INPUT] {arguments}")

    result = None
    failed = False

    # Check whether human approval is required.
    if tool_name in APPROVAL_REQUIRED:

        if state.get("approval_response") is not True:

            result = {
                "success": False,
                "rejected": True,
                "message": "User rejected this note operation."
            }

        else:

            try:
                result = TOOL_MAP[tool_name].invoke(arguments)

            except Exception as e:
                result = {
                    "success": False,
                    "error": str(e)
                }

    else:

        try:
            result = TOOL_MAP[tool_name].invoke(arguments)

        except Exception as e:
            result = {
                "success": False,
                "error": str(e)
            }

    # Determine whether the tool failed.
    if isinstance(result, dict):

        failed = (
            result.get("success") is False
            and not result.get("rejected", False)
        )

    current_retry = state.get("retry_count", 0)

    if failed:
        current_retry += 1

    
    # Return tool output to the LLM.
    tool_messages = [
        ToolMessage(
            content=json.dumps(
                result,
                default=str,
                ensure_ascii=False
            ),
            tool_call_id=tool_call_id,
            name=tool_name
        )
    ]

    tool_results = [{
        "tool": tool_name,
        "arguments": arguments,
        "result": result
    }]

    # Stop after reaching the retry limit.
    if current_retry >= MAX_RETRIES:

        for remaining in remaining_calls:

            skipped_result = {
                "success": False,
                "message": (
                    "Skipped because the maximum "
                    "retry limit was reached."
                )
            }

            tool_messages.append(
                ToolMessage(
                    content=json.dumps(skipped_result),
                    tool_call_id=remaining["id"],
                    name=remaining["name"]
                )
            )

            tool_results.append({
                "tool": remaining["name"],
                "arguments": remaining["args"],
                "result": skipped_result
            })

        remaining_calls = []

    # Prepare approval for the next pending tool.
    next_approval = None

    if remaining_calls:

        next_call = remaining_calls[0]

        if next_call["name"] in APPROVAL_REQUIRED:

            next_approval = {
                "tool": next_call["name"],
                "arguments": next_call["args"]
            }

    print(f"[TOOL RESULT] {tool_name}: {result}")

    return {
        "messages": tool_messages,
        "tool_results": tool_results,

        "selected_tools": (
            state.get("selected_tools", []) + [tool_name]
        ),

        "current_tool": tool_name,
        "current_step": state.get("current_step", 0) + 1,
        "retry_count": current_retry,
        "last_tool_error": failed,

        "pending_tool_calls": remaining_calls,
        "pending_approval": next_approval,
        "approval_response": None
    }


# ==========================================
# 7. CONDITIONAL ROUTING AFTER TOOL
# ==========================================

def route_after_tool(state: AgentState):

    # Stop after two failed executions.
    if state.get("retry_count", 0) >= MAX_RETRIES:
        return "final_response"

    pending = state.get("pending_tool_calls", [])

    # Finish outstanding calls before asking the LLM again.
    if pending:

        next_tool = pending[0]["name"]

        if next_tool in APPROVAL_REQUIRED:
            return "approval"

        return "tool_executor"

    # Ask the LLM to decide what to do next.
    return "agent"


# ==========================================
# 8. FINAL RESPONSE NODE
# ==========================================

def final_response_node(state: AgentState):

    print("\n[FINAL] Preparing final response...")

    messages = state["messages"]

    # Normal case: the agent already generated
    # its final answer.
    if messages:

        last_message = messages[-1]

        if (
            getattr(last_message, "type", "") == "ai"
            and not getattr(last_message, "tool_calls", [])
        ):

            response = last_message.content

            if isinstance(response, str):
                final_text = response
            else:
                final_text = json.dumps(
                    response,
                    default=str
                )

            return {
                "final_response": final_text
            }

    # If retry limit was reached, summarize available
    # information without making additional tool calls.
    try:

        retry_prompt = SystemMessage(
            content=(
                SYSTEM_MESSAGE
                + "\n\nThe tool execution limit has been reached. "
                "Do not request more tools. Give the user the best "
                "answer possible using the available tool results. "
                "Clearly mention any failed or incomplete operations."
            )
        )

        response = llm.invoke([
            retry_prompt,
            *messages
        ])

        final_text = response.content

        if not isinstance(final_text, str):
            final_text = json.dumps(
                final_text,
                default=str
            )

    except Exception as e:

        final_text = (
            "The task could not be fully completed. "
            f"Reason: {str(e)}"
        )

    return {
        "final_response": final_text
    }


# ==========================================
# 9. BUILD LANGGRAPH STATEGRAPH
# ==========================================

def build_agent(checkpointer):

    workflow = StateGraph(AgentState)

    # Register nodes
    workflow.add_node("agent", agent_node)
    workflow.add_node("tool_executor", tool_executor)
    workflow.add_node("approval", approval_node)
    workflow.add_node("final_response", final_response_node)

    # Starting point
    workflow.add_edge(START, "agent")

    # Conditional routing after the LLM
    workflow.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "approval": "approval",
            "tool_executor": "tool_executor",
            "final_response": "final_response"
        }
    )

    # Approval always leads to tool execution.
    workflow.add_edge(
        "approval",
        "tool_executor"
    )

    # Conditional routing after tool execution
    workflow.add_conditional_edges(
        "tool_executor",
        route_after_tool,
        {
            "approval": "approval",
            "tool_executor": "tool_executor",
            "agent": "agent",
            "final_response": "final_response"
        }
    )

    # Finish the workflow
    workflow.add_edge(
        "final_response",
        END
    )

    # Compile with persistent checkpointer
    graph = workflow.compile(
        checkpointer=checkpointer
    )

    return graph
