import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///mindmate.db")

# Bot settings
DAILY_REMINDER_TIME = "20:00"
SUPPORT_CHAT_LINK = "https://t.me/example_support_group"
PRIVACY_POLICY_LINK = "https://example.com/privacy"