import os

# Module level variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT")
OUTPUT_DIR = "output"

class Config:
    GEMINI_API_KEY = GEMINI_API_KEY
    LLM_PROVIDER = LLM_PROVIDER
    OLLAMA_MODEL = OLLAMA_MODEL
    OLLAMA_BASE_URL = OLLAMA_BASE_URL
    EMAIL_SENDER = EMAIL_SENDER
    EMAIL_PASSWORD = EMAIL_PASSWORD
    EMAIL_RECIPIENT = EMAIL_RECIPIENT
    OUTPUT_DIR = OUTPUT_DIR
    
    @staticmethod
    def ensure_output_dir():
        if not os.path.exists(OUTPUT_DIR):
            os.makedirs(OUTPUT_DIR)
