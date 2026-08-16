import os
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

    @contextmanager
    def get_connection(self, read_only: bool = False) -> Generator[duckdb.DuckDBPyConnection, None, None]:
        """Context manager providing a safe, isolated DuckDB connection."""
        conn = duckdb.connect(database=str(self.db_path), read_only=read_only)
        try:
            yield conn
        finally:
            conn.close()

    @staticmethod
    def create_sandbox_connection() -> duckdb.DuckDBPyConnection:
        """Creates an isolated in-memory DuckDB connection for query execution sandboxing."""
        return duckdb.connect(database=":memory:")

db_manager = DatabaseManager()
