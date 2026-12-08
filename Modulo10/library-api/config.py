import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "5001"))
    DATABASE_URL = os.getenv("DATABASE_URL", "")
    JSON_SORT_KEYS = False