import os
from pathlib import Path
from dotenv import load_dotenv

# Paths
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
WORKSPACE_DIR = Path("/home/upc/every_thing_claude")
MEMORY_FILE = BASE_DIR / "memory.json"

# Telegram Bot Token (@PradeepLocalBot)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8500711234:AAGLv5ow0eTmSDYMrnjSkv9ubdLLoJcka4M")

# OmniRoute Configuration
OMNIROUTE_URL = os.getenv("OMNIROUTE_URL", "http://127.0.0.1:20128/api/v1")
OMNIROUTE_API_KEY = os.getenv("OMNIROUTE_API_KEY", "sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA")
PRIMARY_CLOUD_MODEL = "openrouter/openai/gpt-6-astra"

# Ollama Fallback Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_LOCAL_MODEL = "gemma4:12b"
FALLBACK_LOCAL_MODEL = "llama3.1:8b"

# Email Configuration
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "depradeep64@gmail.com")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD", "")
DEFAULT_TARGET_EMAIL = os.getenv("DEFAULT_TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")
