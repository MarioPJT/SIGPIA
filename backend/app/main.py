"""
main.py - Punto de entrada de la aplicación SIGPIA
FastAPI + SQLAlchemy 2.x
"""

import os
import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import verify_connection

# Carga variables de entorno
load_dotenv()

# ---------------------------------------------------------------------------
# Configuración de logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("sigpia")


# ---------------------------------------------------------------------------
# Lifespan (startup / shutdown)
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────
    logger.info("Iniciando SIGPIA API...")
    try:
        verify_connection()
        logger.info("Conexión a la base de datos verificada correctamente.")
    except RuntimeError as exc:
        logger.error(str(exc))
        raise

    yield  # La aplicación está en ejecución

    # ── Shutdown ─────────────────────────────────────────────────────────
    logger.info("Apagando SIGPIA API...")


# ---------------------------------------------------------------------------
# Instancia de FastAPI
# ---------------------------------------------------------------------------
app = FastAPI(
    title="SIGPIA API",
    description="Sistema de Gestión — SIGPIA",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)


# ---------------------------------------------------------------------------
# Middlewares
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Manejador global de excepciones no controladas
# ---------------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    logger.exception("Error no controlado: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor."},
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@app.get(
    "/",
    summary="Estado de la API",
    tags=["Health"],
    response_description="Confirmación de que la API está activa",
)
async def root() -> dict:
    """Endpoint raíz — verifica que SIGPIA API está en ejecución."""
    return {"message": "SIGPIA API running"}