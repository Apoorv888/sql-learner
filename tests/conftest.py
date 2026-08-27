import pytest
import os
from pathlib import Path
from src.repositories.db import DatabaseManager, db_manager
from src.repositories.schema_init import init_db
from app import create_app

@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory):
    """Creates a temporary test DuckDB database path."""
    tmp_dir = tmp_path_factory.mktemp("test_db")
    return tmp_dir / "test_sql_arena.duckdb"

@pytest.fixture(scope="session")
def test_db_manager(test_db_path):
    """Initializes and provides a test database manager."""
    db_manager.db_path = test_db_path
    if db_manager._conn:
        try:
            db_manager._conn.close()
        except Exception:
            pass
        db_manager._conn = None

    mgr = DatabaseManager(test_db_path)
    init_db(mgr)
    return mgr

@pytest.fixture
def app_client(test_db_manager):
    """Provides a Flask test client configured with the test database."""
    app = create_app()
    app.config["TESTING"] = True
    app.config["DB_PATH"] = test_db_manager.db_path
    with app.test_client() as client:
        yield client
