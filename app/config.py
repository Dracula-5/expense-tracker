from pathlib import Path
import secrets

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "app" / "templates"
STATIC_DIR = BASE_DIR / "app" / "static"
DB_FILE = DATA_DIR / "expense_tracker.sqlite"
DATABASE_URL = f"sqlite:///{DB_FILE}"

DATA_DIR.mkdir(parents=True, exist_ok=True)

# Session secret
SECRET_KEY = secrets.token_hex(32)

# App settings
APP_NAME = "Smart Expense Tracker"
