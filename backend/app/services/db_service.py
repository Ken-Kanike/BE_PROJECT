import sys
from pathlib import Path

# Ensure root BE_PROJECT is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DB_DIR = PROJECT_ROOT / "db"
if str(DB_DIR) not in sys.path:
    sys.path.insert(0, str(DB_DIR))

try:
    from db.database import db_manager, DatabaseManager
except ImportError:
    from database import db_manager, DatabaseManager  # type: ignore

__all__ = ["db_manager", "DatabaseManager"]
