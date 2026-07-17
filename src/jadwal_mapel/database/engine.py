"""
SQLAlchemy engine dan session factory.
Mengelola koneksi ke database SQLite lokal.
"""
import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session

from jadwal_mapel.database.models import Base

# Path default database — di samping file executable / di folder proyek
_DB_DIR = os.path.join(os.path.expanduser("~"), ".jadwal_mapel")
_DB_PATH = os.path.join(_DB_DIR, "jadwal_mapel.db")

engine = None
SessionLocal: sessionmaker[Session] | None = None


def _enable_wal_and_fk(dbapi_conn, connection_record):
    """Aktifkan WAL mode dan foreign keys untuk SQLite."""
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def init_db(db_path: str | None = None) -> None:
    """
    Inisialisasi database: buat engine, session factory, dan tabel.
    
    Args:
        db_path: Path ke file database. Jika None, gunakan default.
    """
    global engine, SessionLocal

    if db_path is None:
        db_path = _DB_PATH

    # Pastikan direktori ada
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    db_url = f"sqlite:///{db_path}"
    engine = create_engine(db_url, echo=False)

    # Aktifkan WAL mode dan foreign keys
    event.listen(engine, "connect", _enable_wal_and_fk)

    # Buat session factory
    SessionLocal = sessionmaker(bind=engine)

    # Buat semua tabel jika belum ada
    Base.metadata.create_all(engine)


def get_session() -> Session:
    """Dapatkan session database baru."""
    if SessionLocal is None:
        raise RuntimeError("Database belum diinisialisasi. Panggil init_db() terlebih dahulu.")
    return SessionLocal()


def get_db_path() -> str:
    """Dapatkan path ke file database aktif."""
    if engine is None:
        return _DB_PATH
    # Ekstrak path dari URL
    url_str = str(engine.url)
    return url_str.replace("sqlite:///", "")
