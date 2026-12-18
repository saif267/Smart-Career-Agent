# Smart-Career-Agent

An AI-powered personal research and task assistant built using **Python, LangGraph, Groq, Tavily, and Streamlit**.

The project focuses on software development, career growth, programming technologies, and AI research. It uses a custom LangGraph workflow to understand user requests, select appropriate tools, execute tasks, and generate helpful responses.

## 1. Project Overview

The Smart Career Research & Task Agent is designed to work as an intelligent assistant that can:

- Search the internet for recent information and technology updates.
- Retrieve background knowledge from Wikipedia.
- Perform mathematical calculations safely.
- Provide current date and time information.
- Recommend skills for software development career paths.
- Store, search, list, and delete personal notes.
- Maintain conversation state using persistent SQLite checkpoints.
- Request user approval before saving or deleting notes.

The application provides a Streamlit-based chat interface for interacting with the agent.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangGraph | Agent workflow and state management |
| LangChain | Tool integration and LLM communication |
| Groq | Large Language Model inference |
| Tavily | Real-time web search |
| Wikipedia | Background knowledge retrieval |
| SQLite | Notes storage and conversation checkpoints |
| Streamlit | Interactive user interface |
| Python-dotenv | Environment variable management |

## 3. Project Features

### Research Tools

**1. Tavily Search**

Searches the internet for recent information, technology news, updates, and relevant sources.

**2. Wikipedia Search**

Retrieves background information and explanations from Wikipedia.

**3. Calculator**

Performs mathematical calculations using a restricted Python AST-based evaluator instead of unrestricted `eval()`.

**4. Date and Time**

Provides the current date, time, and weekday for a requested timezone. The default timezone is Asia/Karachi.

**5. Career Skill Analyzer**

Provides skill recommendations for software development domains such as:

- Unity Development
- Flutter Development
- Artificial Intelligence
- Python Development
- Software Engineering

### Notes Manager

The Notes Manager provides four operations:

- Save Note
- List Notes
- Search Notes
- Delete Note

SQLite is used to persist notes.

The agent requires user approval before executing note-saving or note-deletion operations.

### Persistent Memory

LangGraph's SQLite checkpointer stores conversation state.

Each conversation uses a unique thread ID, allowing the agent to maintain separate conversation contexts.

### Streamlit Interface

The application provides a chat-based interface where users can ask questions and interact with the agent.

The interface also displays workflow progress and provides approval controls for note operations.

## 4. LangGraph Architecture

The application uses a custom `StateGraph` rather than a prebuilt agent executor.

The workflow consists of the following main nodes:

1. **Agent Node:** Receives the user's request and decides which tool to use.
2. **Tool Executor Node:** Executes the selected tool and returns its result.
3. **Approval Node:** Pauses execution and requests user permission for sensitive note operations.
4. **Final Response Node:** Generates the final response using the available information.

The graph uses conditional routing to decide which node should execute next.

### Workflow

```mermaid
flowchart TD
    A([Start]) --> B[Agent Node]
    B --> C{Tool Required?}
    C -->|No| F[Final Response]
    C -->|Yes| D{Approval Required?}
    D -->|Yes| E[User Approval]
    D -->|No| G[Tool Executor]
    E -->|Approved| G
    E -->|Rejected| G
    G --> H{More Tools?}
    H -->|Yes| D
    H -->|No| B
    B --> F
    F --> I([End])
```

## 5. Project Structure

```text
Smart-Career-Agent/
│
├── app.py
├── agent.py
├── state.py
├── tools.py
├── notes_manager.py
├── prompts.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
├── README.md
│
└── data/
    ├── notes.db
    └── agent_memory.db
```

### File Description

| File | Description |
|---|---|
| `app.py` | Streamlit application and chat interface |
| `agent.py` | LangGraph workflow, nodes, routing, and tool execution |
| `state.py` | Custom agent state definition |
| `tools.py` | Research, calculator, date/time, and career tools |
| `notes_manager.py` | SQLite-based notes management |
| `prompts.py` | Agent system instructions and personality |
| `config.py` | Configuration, API keys, and database paths |
| `requirements.txt` | Python dependencies |
| `.env` | Private API credentials |
| `data/` | Local SQLite databases |

## 6. Installation and Setup

### Prerequisites

- Python installed on your computer.
- A Groq API key.
- A Tavily API key.
- Git.
- Visual Studio Code or another Python editor.

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Smart-Career-Agent
```

Replace the repository URL with your GitHub repository URL.

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the root project directory.

Add:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Replace the placeholders with your actual API keys.

**Important:** Never upload your `.env` file or expose API keys on GitHub.

### Step 5: Run the application

```bash
python -m streamlit run app.py
```

The application will normally be available at:

```text
http://localhost:8501
```

## 7. Database Storage

The project uses two SQLite databases.

**notes.db**

Stores user-created notes, including their IDs, titles, content, and creation timestamps.

**agent_memory.db**

Stores LangGraph conversation checkpoints and persistent workflow state.

Both databases are created automatically when the application initializes.

The `data/` directory is excluded from Git using `.gitignore`.

## 8. Example Queries

Users can interact with the agent using natural language.

Examples:

**Research**

"Search for the latest developments in artificial intelligence."

**Wikipedia**

"Explain machine learning using Wikipedia."

**Calculator**

"Calculate the total cost of 12 months at 45,000 per month."

**Date and Time**

"What is the current date and time in Pakistan?"

**Career Advice**

"What skills should I learn to become a Flutter developer?"

**Notes**

"Save a note about my LangGraph learning progress."

"Show all my saved notes."

"Search my notes for Python."

## 9. Security and Reliability

- API credentials are loaded from environment variables.
- `.env` is excluded from version control.
- The calculator restricts supported mathematical operations.
- SQLite queries use parameterized SQL.
- Note-saving and deletion operations require user approval.
- LangGraph uses persistent checkpoints to retain conversation state.

## 10. Current Development Status

This repository represents the initial implementation and submission of the assignment.

The core agent workflow, tool integration, SQLite note management, human approval mechanism, and Streamlit interface have been implemented and tested.

Additional enhancements and any remaining assignment requirements will be incorporated in subsequent development.

## 11. Future Improvements

- Improved retry and error-recovery mechanisms.
- More advanced conversation history management.
- Streaming individual LLM response tokens.
- Long-conversation summarization.
- Enhanced notes management interface.
- Additional career research tools.

## 12. Author

**Smart Career Research & Task Agent**

Developed as a Python and LangGraph-based AI agent project.

**Domain:** Career Development and Software Engineering

**Status:** Initial submission.