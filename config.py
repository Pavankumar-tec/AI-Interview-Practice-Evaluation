import os
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = (
    Path(tempfile.gettempdir()) / 'interview_practice.db'
    if os.environ.get('VERCEL')
    else BASE_DIR / 'interview_practice.db'
)
DATABASE_PATH = Path(os.environ.get('DATABASE_PATH', str(DEFAULT_DB_PATH)))
