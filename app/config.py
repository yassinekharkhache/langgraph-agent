import os

from dotenv import load_dotenv

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

GMAIL_CREDENTIALS_PATH = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
GMAIL_TOKEN_PATH = os.getenv("GMAIL_TOKEN_PATH", "token.json")

# Hard cap on agent <-> tools round trips, protects against runaway tool loops.
RECURSION_LIMIT = int(os.getenv("RECURSION_LIMIT", "8"))
