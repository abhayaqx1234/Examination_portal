from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.dependencies.database import get_db
from app.database import DB_DIALECT

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Health check endpoint")
def health_check(db: Session = Depends(get_db)):
    """
    Checks the service status and database connectivity.
    """
    db_status = "connected"
    http_status = status.HTTP_200_OK

    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        db_status = f"unhealthy: {str(exc)}"
        http_status = status.HTTP_503_SERVICE_UNAVAILABLE

    response_data = {
        "status": "ok" if http_status == status.HTTP_200_OK else "error",
        "database": {
            "status": db_status,
            "dialect": DB_DIALECT
        }
    }

    return JSONResponse(status_code=http_status, content=response_data)
