import os
from pathlib import Path

# Load a local .env if present (no hard dependency on python-dotenv).
def _load_dotenv():
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

_load_dotenv()

# Provider keys (never hardcode secrets — read from env / .env only).
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Model choices (overridable via env).
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# Auto-select a provider unless one is forced via LLM_PROVIDER.
def resolve_provider() -> str:
    forced = os.getenv("LLM_PROVIDER")
    if forced:
        return forced
    if GROQ_API_KEY:
        return "groq"
    if GEMINI_API_KEY:
        return "gemini"
    return "mock"

# Target languages for the full project. Phase A runs English first;
# the structure is ready for Tamil/Hindi expansion.
TARGET_LANGUAGES = ["en", "ta", "hi"]
DEFAULT_LANGUAGE = "en"

# Output locations.
OUTPUT_ROOT = Path(os.getenv("STORY_OUTPUT_DIR", "output/story"))

# Semantic Scholar (free, no key required for low volume).
SEMANTIC_SCHOLAR_BASE = "https://api.semanticscholar.org/graph/v1"
