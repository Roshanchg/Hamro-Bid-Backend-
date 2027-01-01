import os
from pathlib import Path

from dotenv import load_dotenv

rootdir = Path(__file__).parent.parent.resolve()

load_dotenv(dotenv_path=rootdir.joinpath(".env"))

PROJECT_NAME = "Hamro Bid"

DB_ENGINE_NAME = "postgres"
DB_FILE_NAME = "testdb"

DB_USERNAME = os.getenv("DB_USERNAME")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DATABASE = os.getenv("DB_DATABASE")
DB_URL = os.getenv("DB_URL")

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
PROFILE_PIC_DIR = UPLOAD_DIR.joinpath("pfp")
PROFILE_PIC_DIR.mkdir(exist_ok=True)
ITEMS_DIR = UPLOAD_DIR.joinpath("items")
ITEMS_DIR.mkdir(exist_ok=True)


MAIL_USERNAME = os.getenv("MAIL_USERNAME")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
MAIL_FROM = os.getenv("MAIL_EMAIL")

MAX_OTP_ATTEMPTS = 5

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
