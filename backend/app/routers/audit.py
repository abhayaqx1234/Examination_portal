from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import require_admin
from app.models.user import User
from app.services import audit_service

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    action: str
    target_type: Optional[str] = None
    target_id: Optional[int] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


@router.get("/", summary="List audit log entries (Admin only)")
def list_audit_logs(
    user_id: Optional[int] = Query(None),
    action: Optional[str] = Query(None),
    target_type: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    records, total = audit_service.get_audit_logs(
        db, user_id=user_id, action=action, target_type=target_type, skip=skip, limit=limit
    )
    return {
        "total": total,
        "logs": [AuditLogResponse.model_validate(r) for r in records]
    }
