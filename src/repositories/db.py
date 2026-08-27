import os
import threading
import duckdb
from pathlib import Path
from contextlib import contextmanager
from typing import Generator
from config import config

class DatabaseManager:
    """Manages connections to the persistent application DuckDB database."""
    
    def __init__(self, db_path: Path | str | None = None):
        self.db_path = Path(db_path) if db_path else config.DB_PATH
        # Ensure parent directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = None

    def _get_connection(self) -> duckdb.DuckDBPyConnection:
        if self._conn is None:
            self._conn = duckdb.connect(database=str(self.db_path), read_only=False)
        return self._conn

    @contextmanager
    def get_connection(self, read_only: bool = False) -> Generator[duckdb.DuckDBPyConnection, None, None]:
        """Context manager providing a safe, thread-locked DuckDB connection cursor."""
        with self._lock:
            db = self._get_connection()
            cursor = db.cursor()
            try:
                yield cursor
            finally:
                cursor.close()

    @staticmethod
    def create_sandbox_connection() -> duckdb.DuckDBPyConnection:
        """Creates an isolated in-memory DuckDB connection for query execution sandboxing."""
        return duckdb.connect(database=":memory:")

db_manager = DatabaseManager()
