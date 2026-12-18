from sqlalchemy import create_engine, text
from .config import settings

kwargs = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=kwargs, pool_pre_ping=True)

def init_db():
    with engine.begin() as conn:
        if settings.database_url.startswith("sqlite"):
            conn.execute(text("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"))
        else:
            conn.execute(text("CREATE TABLE IF NOT EXISTS events (id SERIAL PRIMARY KEY, event_type VARCHAR(80) NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"))

def record_event(kind: str):
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO events (event_type) VALUES (:kind)"), {"kind": kind})
