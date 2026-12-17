import os
from pathlib import Path

from dotenv import load_dotenv

rootdir = Path(__file__).parent.parent.resolve()

load_dotenv(dotenv_path=rootdir.joinpath(".env"))

PROJECT_NAME = "Hamro Bid"

DB_ENGINE_NAME = "sqlite"
DB_FILE_NAME = "testdb"


JWT_SECRET = os.getenv("JWT_SECRET")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
PROFILE_PIC_DIR = UPLOAD_DIR.joinpath("pfp")
PROFILE_PIC_DIR.mkdir(exist_ok=True)
ITEMS_DIR = UPLOAD_DIR.joinpath("items")
ITEMS_DIR.mkdir(exist_ok=True)
