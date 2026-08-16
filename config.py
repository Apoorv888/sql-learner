import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

class Config:
    BASE_DIR = BASE_DIR
    DATA_DIR = BASE_DIR / os.getenv("APP_DATA_DIR", "data")
    DB_PATH = BASE_DIR / os.getenv("DB_PATH", "data/sql_arena.duckdb")
    DATASETS_DIR = DATA_DIR / "datasets"
    
    # Server configuration
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
    PORT = int(os.getenv("PORT", 5000))
    HOST = os.getenv("HOST", "127.0.0.1")
    
    # Gemini AI configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    # Pedagogical / Learning settings
    DEFAULT_TEACHING_STYLE = os.getenv("DEFAULT_TEACHING_STYLE", "socratic")
    DEFAULT_LANGUAGE = os.getenv("DEFAULT_LANGUAGE", "Hinglish")
    DIRECT_SOLUTION_ALLOWED = os.getenv("DIRECT_SOLUTION_ALLOWED", "false").lower() == "true"
    
    # Query execution safety limits
    QUERY_TIMEOUT_SECONDS = 3.0
    MAX_RESULT_ROWS = 500

config = Config()
