import time
import duckdb
from pathlib import Path
from typing import Any, Dict, List, Optional
from config import config

class SQLExecutionResult:
    """Encapsulates the outcome of a sandboxed SQL execution."""
    def __init__(
        self,
        success: bool,
        columns: Optional[List[str]] = None,
        column_types: Optional[List[str]] = None,
        rows: Optional[List[List[Any]]] = None,
        row_count: int = 0,
        execution_time_ms: float = 0.0,
        error_message: Optional[str] = None,
        error_code: Optional[str] = None
    ):
        self.success = success
        self.columns = columns or []
        self.column_types = column_types or []
        self.rows = rows or []
        self.row_count = row_count
        self.execution_time_ms = execution_time_ms
        self.error_message = error_message
        self.error_code = error_code

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "columns": self.columns,
            "column_types": self.column_types,
            "rows": self.rows,
            "row_count": self.row_count,
            "execution_time_ms": round(self.execution_time_ms, 2),
            "error_message": self.error_message,
            "error_code": self.error_code
        }

class SQLExecutionService:
    """Sandboxed, read-only SQL Execution Service using isolated DuckDB instances."""

    @classmethod
    def get_dataset_sql(cls, dataset_id: str) -> str:
        """Loads dataset DDL and seed SQL from file."""
        dataset_file = config.DATASETS_DIR / f"{dataset_id}.sql"
        if not dataset_file.exists():
            raise FileNotFoundError(f"Dataset definition not found: {dataset_file}")
        return dataset_file.read_text(encoding="utf-8")

    @classmethod
    def execute_query(
        cls,
        query: str,
        dataset_id: str = "company_hr",
        custom_seed_sql: Optional[str] = None,
        max_rows: int = config.MAX_RESULT_ROWS
    ) -> SQLExecutionResult:
        """
        Executes user SQL inside a dedicated in-memory DuckDB sandbox.
        Guarantees isolation from the application metadata database.
        """
        if not query or not query.strip():
            return SQLExecutionResult(
                success=False,
                error_message="Query is empty. Please enter a valid SQL query.",
                error_code="EMPTY_QUERY"
            )

        start_time = time.perf_counter()
        sandbox_conn = duckdb.connect(database=":memory:")

        try:
            # 1. Populate Sandbox with Dataset DDL & Seed Data
            dataset_sql = cls.get_dataset_sql(dataset_id)
            sandbox_conn.execute(dataset_sql)

            # 2. Apply any custom seed overrides (for edge-case test runs)
            if custom_seed_sql:
                sandbox_conn.execute(custom_seed_sql)

            # 3. Execute User Query
            cursor = sandbox_conn.cursor()
            cursor.execute(query)
            
            # Fetch column descriptions
            if cursor.description is not None:
                columns = [desc[0] for desc in cursor.description]
                # Extract string types
                column_types = [str(desc[1]) if len(desc) > 1 and desc[1] is not None else "VARCHAR" for desc in cursor.description]
                
                # Fetch rows with row limit to prevent memory exhaustion
                raw_rows = cursor.fetchmany(max_rows)
                
                # Normalize types to JSON-safe representations
                normalized_rows = []
                for row in raw_rows:
                    normalized_row = []
                    for val in row:
                        if val is None:
                            normalized_row.append(None)
                        elif isinstance(val, (int, float, bool, str)):
                            normalized_row.append(val)
                        else:
                            normalized_row.append(str(val))
                    normalized_rows.append(normalized_row)

                execution_time = (time.perf_counter() - start_time) * 1000.0
                return SQLExecutionResult(
                    success=True,
                    columns=columns,
                    column_types=column_types,
                    rows=normalized_rows,
                    row_count=len(normalized_rows),
                    execution_time_ms=execution_time
                )
            else:
                execution_time = (time.perf_counter() - start_time) * 1000.0
                return SQLExecutionResult(
                    success=True,
                    columns=[],
                    rows=[],
                    row_count=0,
                    execution_time_ms=execution_time
                )

        except duckdb.ParserException as e:
            execution_time = (time.perf_counter() - start_time) * 1000.0
            return SQLExecutionResult(
                success=False,
                execution_time_ms=execution_time,
                error_message=str(e),
                error_code="SYNTAX_ERROR"
            )
        except duckdb.BinderException as e:
            execution_time = (time.perf_counter() - start_time) * 1000.0
            return SQLExecutionResult(
                success=False,
                execution_time_ms=execution_time,
                error_message=str(e),
                error_code="BINDER_ERROR"
            )
        except duckdb.CatalogException as e:
            execution_time = (time.perf_counter() - start_time) * 1000.0
            return SQLExecutionResult(
                success=False,
                execution_time_ms=execution_time,
                error_message=str(e),
                error_code="CATALOG_ERROR"
            )
        except Exception as e:
            execution_time = (time.perf_counter() - start_time) * 1000.0
            return SQLExecutionResult(
                success=False,
                execution_time_ms=execution_time,
                error_message=f"Execution failed: {str(e)}",
                error_code="RUNTIME_ERROR"
            )
        finally:
            sandbox_conn.close()

    @classmethod
    def get_dataset_schema_preview(cls, dataset_id: str) -> Dict[str, Any]:
        """
        Retrieves all table schemas, columns, types, and top 3 preview rows for a dataset.
        Useful for rendering the schema explorer pane in the UI.
        """
        sandbox_conn = duckdb.connect(database=":memory:")
        try:
            dataset_sql = cls.get_dataset_sql(dataset_id)
            sandbox_conn.execute(dataset_sql)
            
            tables_data = {}
            tables = [r[0] for r in sandbox_conn.execute("SHOW TABLES").fetchall()]
            
            for tbl in tables:
                columns_info = sandbox_conn.execute(f"DESCRIBE {tbl}").fetchall()
                cols = [{"name": c[0], "type": c[1], "null": c[2]} for c in columns_info]
                
                # Get sample 3 rows
                sample_rows = sandbox_conn.execute(f"SELECT * FROM {tbl} LIMIT 3").fetchall()
                formatted_samples = [
                    [str(v) if v is not None else "NULL" for v in row]
                    for row in sample_rows
                ]
                
                tables_data[tbl] = {
                    "columns": cols,
                    "sample_rows": formatted_samples
                }
            return tables_data
        finally:
            sandbox_conn.close()
