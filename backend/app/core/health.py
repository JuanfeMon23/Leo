"""Healthcheck de infraestructura: `GET /api/v1/health`.

Publico a proposito (sin sesion, DPoP ni limitador): lo consulta Docker.
Solo hace un `SELECT 1`; no depende de datos sembrados.
"""

from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import SessionDep
from app.core.exceptions import DatabaseUnavailableError
from app.core.schemas import HealthRead, error_responses

health_router = APIRouter(tags=["health"])


async def check_database(session: SessionDep) -> HealthRead:
    try:
        await session.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError) as error:
        raise DatabaseUnavailableError(
            "La base de datos no está disponible.",
            details={"reason": type(error).__name__},
        ) from error
    return HealthRead(status="ok", database="ok")


@health_router.get("/health", response_model=HealthRead, responses=error_responses(503))
async def get_health(session: SessionDep) -> HealthRead:
    return await check_database(session)
