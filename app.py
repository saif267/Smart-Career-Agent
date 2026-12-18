
import streamlit as st
import uuid
import sqlite3
from datetime import datetime
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.types import Command
from langgraph.checkpoint.sqlite import SqliteSaver

from config import MEMORY_DB
from agent import build_agent


# --------------------------------
# 1. Streamlit page configuration
# --------------------------------

st.set_page_config(
    page_title="Smart Career Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Smart Career Research Agent")
st.caption("Your AI assistant for software development, career growth, and technology research.")


# --------------------------------
# 2. Create persistent LangGraph agent
# --------------------------------

@st.cache_resource
def get_agent():

    # Keep the SQLite connection alive while Streamlit runs
    checkpointer_context = SqliteSaver.from_conn_string(str(MEMORY_DB))
    checkpointer = checkpointer_context.__enter__()

    graph = build_agent(checkpointer)

    return graph, checkpointer_context


graph, checkpointer_context = get_agent()

# --------------------------------
# CHAT HISTORY MANAGEMENT
# --------------------------------

def initialize_chat_history():

    with sqlite3.connect(str(MEMORY_DB)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS chat_threads (
                thread_id TEXT PRIMARY KEY,
                title TEXT,
                created_at TEXT,
                updated_at TEXT
            )
        """)


def save_chat_thread(thread_id, title):

    now = datetime.now().isoformat(timespec="seconds")

    with sqlite3.connect(str(MEMORY_DB)) as conn:

        conn.execute("""
            INSERT INTO chat_threads
            (thread_id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?)

            ON CONFLICT(thread_id)
            DO UPDATE SET
                title = CASE
                    WHEN chat_threads.title = 'New Chat'
                    THEN excluded.title
                    ELSE chat_threads.title
                END,
                updated_at = excluded.updated_at
        """, (thread_id, title, now, now))


def load_chat_threads():

    with sqlite3.connect(str(MEMORY_DB)) as conn:

        return conn.execute("""
            SELECT thread_id, title
            FROM chat_threads
            ORDER BY updated_at DESC
        """).fetchall()


initialize_chat_history() 

# --------------------------------
# 3. Create a conversation thread
# --------------------------------

if "thread_id" not in st.session_state:

    st.session_state.thread_id = str(uuid.uuid4())

    save_chat_thread(
        st.session_state.thread_id,
        "New Chat"
    )

thread_id = st.session_state.thread_id

config = {
    "configurable": {
        "thread_id": thread_id
    }
}

thread_id = st.session_state.thread_id

config = {
    "configurable": {
        "thread_id": thread_id
    }
}


# --------------------------------
# 4. New conversation button
# --------------------------------

with st.sidebar:

    st.title("💬 Chat History")

    if st.button("➕ New Chat", use_container_width=True):

        new_id = str(uuid.uuid4())

        st.session_state.thread_id = new_id

        save_chat_thread(new_id, "New Chat")

        st.rerun()

    st.divider()

    chats = load_chat_threads()

    for chat_id, title in chats:

        if st.button(
            f"💬 {title}",
            key=f"chat_{chat_id}",
            use_container_width=True
        ):

            st.session_state.thread_id = chat_id

            st.rerun()

# --------------------------------
# 5. Run the agent and show progress
# --------------------------------

def run_agent(input_data):

    try:
        with st.status("Agent is working...", expanded=True) as status:

            for update in graph.stream(
                input_data,
                config,
                stream_mode="updates"
            ):

                for node_name in update:

                    if node_name == "agent":
                        status.write("🧠 Agent is thinking...")

                    elif node_name == "tool_executor":
                        status.write("🔧 Executing selected tool...")

                    elif node_name == "approval":
                        status.write("⏳ Processing approval...")

                    elif node_name == "final_response":
                        status.write("✍️ Preparing final response...")

            status.update(
                label="Agent workflow completed",
                state="complete"
            )

    except Exception as e:
        st.error(f"Agent Error: {str(e)}")


# --------------------------------
# 6. Get current conversation state
# --------------------------------

def get_current_state():

    snapshot = graph.get_state(config)

    if snapshot and snapshot.values:
        return snapshot.values

    return {}


# --------------------------------
# 7. Display conversation history
# --------------------------------

def display_messages():

    state = get_current_state()
    messages = state.get("messages", [])

    for message in messages:

        if isinstance(message, HumanMessage):

            with st.chat_message("user"):
                st.markdown(message.content)

        elif isinstance(message, AIMessage):

            # Do not display intermediate tool-calling messages
            if message.tool_calls:
                continue

            if message.content:

                with st.chat_message("assistant"):
                    st.markdown(message.content)


# --------------------------------
# 8. Handle pending note approval
# --------------------------------

def display_approval():

    state = get_current_state()
    pending = state.get("pending_approval")

    if pending:

        st.warning("The agent needs your approval before modifying your notes.")

        st.write("Requested action:")
        st.json(pending)

        col1, col2 = st.columns(2)

        with col1:

            if st.button("✅ Approve", use_container_width=True):

                run_agent(
                    Command(
                        resume={"approved": True}
                    )
                )

                st.rerun()

        with col2:

            if st.button("❌ Reject", use_container_width=True):

                run_agent(
                    Command(
                        resume={"approved": False}
                    )
                )

                st.rerun()

        return True

    return False


# --------------------------------
# 9. Display existing conversation
# --------------------------------

display_messages()


# --------------------------------
# 10. User input
# --------------------------------

approval_pending = display_approval()

if not approval_pending:

    user_prompt = st.chat_input(
        "Ask about software development, career growth, or technology..."
    )

    if user_prompt:
       
        save_chat_thread(
         thread_id,
         user_prompt[:40]
         )

        initial_state = {

            "messages": [
                HumanMessage(content=user_prompt)
            ],

            "user_input": user_prompt,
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

        run_agent(initial_state)

        st.rerun()
