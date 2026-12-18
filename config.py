
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Automatically create data folder
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Database paths
NOTES_DB = DATA_DIR / "notes.db"
MEMORY_DB = DATA_DIR / "agent_memory.db"

# LLM configuration
MODEL_NAME = "openai/gpt-oss-120b"
TEMPERATURE = 0.2

# Validate API keys
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing in .env")
