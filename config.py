
import os
from dotenv import load_dotenv

load_dotenv(".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
OWNER_USERNAME = os.getenv("OWNER_USERNAME", "").lstrip("@")
UPDATE_CHANNEL = os.getenv("UPDATE_CHANNEL", "https://t.me/ELLIYUPDATE")
MONGO_URI = os.getenv("MONGO_URI", "")
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_BASE_URL = os.getenv(
    "AI_BASE_URL", "https://api.groq.com/openai/v1"
)
AI_MODEL = os.getenv("AI_MODEL", "openai/gpt-oss-20b")
START_IMAGE = os.getenv("START_IMAGE", "assets/start.jpg")

WORDSEEK_ATTEMPTS = 30
WORDSEEK_LENGTHS = (4, 5)
