"""Conexão e inicialização do esquema SQLite."""

from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3

from src.domain.exceptions import ProfilePersistenceError

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS profiles (
    pk TEXT PRIMARY KEY,
    username TEXT NOT NULL,
    full_name TEXT NOT NULL,
    bucket TEXT NOT NULL,
    profile_pic_url TEXT,
    is_following INTEGER NOT NULL DEFAULT 0,
    is_follower INTEGER NOT NULL DEFAULT 0,
    is_verified INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_profiles_bucket ON profiles (bucket);
CREATE INDEX IF NOT EXISTS idx_profiles_flags ON profiles (is_following, is_follower);
"""


class SQLiteDatabase:
    """Gerencia conexões SQLite."""

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _init_schema(self) -> None:
        with self.connection() as conn:
            conn.executescript(SCHEMA_SQL)

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Fornece uma conexão e confirma a transação ao concluir."""
        try:
            with closing(sqlite3.connect(self._db_path, check_same_thread=False)) as conn:
                conn.row_factory = sqlite3.Row
                yield conn
                conn.commit()
        except sqlite3.Error as exc:
            raise ProfilePersistenceError("Falha ao acessar o repositório de perfis.") from exc
