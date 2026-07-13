import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from app.api import media, tweets, users
from app.api.common import create_demo_users
from app.db.database import Base, engine
from app.schemas.error import ErrorResponse

# from psycopg2.errors import UniqueViolation
# Load environment variables from .env file
load_dotenv()
CREATE_DEMO_USERS = os.getenv(
    "CREATE_DEMO_USERS",
    False,
)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="Microblog API",
    description="Корпоративный сервис микроблогов",
    version="1.0.0",
)


try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.error(f"Failed to initialize database: {e}")


if CREATE_DEMO_USERS:
    try:
        create_demo_users()
    except IntegrityError as e:
        logger.info(
            f"User with this key already exists. Skipping sample users creation..."
        )
    except Exception as e:
        logger.error(f"Failed to add demo users: {e}")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Определяем тип ошибки
    if isinstance(exc, IntegrityError):
        error_type = "integrity_error"
        error_message = "Нарушение целостности данных (например, дубликат)."
    elif isinstance(exc, OperationalError):
        error_type = "database_operational_error"
        error_message = "Ошибка соединения или операции с базой данных."
    elif isinstance(exc, SQLAlchemyError):
        error_type = "database_error"
        error_message = str(exc)
    else:
        # Для всех остальных (валидация, логика, прочее)
        error_type = type(exc).__name__
        error_message = str(exc)

    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            result=False,
            error_type=error_type,
            error_message=error_message,
        ).model_dump(),
    )


@app.exception_handler(HTTPException)
async def http_exception_handler_custom(
    request: Request, exc: HTTPException
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            result=False,
            error_type=f"http_{exc.status_code}",
            error_message=exc.detail,
        ).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            result=False,
            error_type="validation_error",
            error_message=str(exc),
        ).model_dump(),
    )


app.include_router(tweets.router, prefix="/api", tags=["tweets"])
app.include_router(users.router, prefix="/api", tags=["users"])
app.include_router(media.router, prefix="/api", tags=["media"])


@app.get("/")
def root():
    return {"message": "Service is running"}
