"""
database.py - Configuración de base de datos para SIGPIA
SQLAlchemy 2.x + MySQL
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import QueuePool

# Carga variables de entorno desde .env
load_dotenv()


def _build_database_url() -> str:
    """Construye la URL de conexión MySQL dinámicamente desde variables de entorno."""
    db_user     = os.getenv("DB_USER", "root")
    db_password = os.getenv("DB_PASSWORD", "")
    db_host     = os.getenv("DB_HOST", "localhost")
    db_port     = os.getenv("DB_PORT", "3306")
    db_name     = os.getenv("DB_NAME", "sigpia_db")

    return (
        f"mysql+pymysql://{db_user}:{db_password}"
        f"@{db_host}:{db_port}/{db_name}"
        f"?charset=utf8mb4"
    )


DATABASE_URL: str = _build_database_url()

# Motor de base de datos
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=int(os.getenv("DB_POOL_SIZE", "10")),
    max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "20")),
    pool_pre_ping=True,       # Verifica la conexión antes de usarla
    pool_recycle=3600,        # Recicla conexiones cada hora
    echo=os.getenv("DB_ECHO", "false").lower() == "true",
)

# Fábrica de sesiones
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# Base declarativa para los modelos ORM
class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# Dependencia de FastAPI — inyección de sesión por request
# ---------------------------------------------------------------------------
def get_db():
    """
    Generador que provee una sesión de BD por request
    y garantiza su cierre al finalizar.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def verify_connection() -> bool:
    """Verifica que la conexión a la base de datos sea exitosa."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        raise RuntimeError(f"No se pudo conectar a la base de datos: {exc}") from exc