from dotenv import load_dotenv
from pathlib import Path
import os
rootdir=(Path(__file__).parent.parent.resolve())

load_dotenv(dotenv_path=rootdir.joinpath(".env"))

PROJECT_NAME="Hamro Bid"

DB_ENGINE_NAME="sqlite"
DB_FILE_NAME="testdb"


JWT_SECRET=os.getenv("JWT_SECRET")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM")