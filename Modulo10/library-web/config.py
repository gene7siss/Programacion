import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:5001")
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", "5"))
    WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0")
    WEB_PORT = int(os.getenv("WEB_PORT", "5000"))