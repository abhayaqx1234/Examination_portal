from typing import Optional, List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.user import User
from app.schemas.topic import TopicCreate, TopicUpdate, TopicResponse
from app.services import topic_service

router = APIRouter(prefix="/topics", tags=["Topic Management"])


@router.post("/", response_model=TopicResponse, status_code=status.HTTP_201_CREATED, summary="Create a new topic (Admin only)")
def create_topic(
    topic_in: TopicCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    topic = topic_service.create_topic(db, topic_in)
    return topic_service.get_topic_by_id(db, topic.id)


@router.get("/", summary="List topics (Authenticated)")
def list_topics(
    subject_id: Optional[int] = Query(None, description="Filter by subject"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    topics, total = topic_service.get_topics(db, subject_id=subject_id, skip=skip, limit=limit)
    return {"total": total, "topics": topics}


@router.get("/{topic_id}", response_model=TopicResponse, summary="Get topic details")
def get_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return topic_service.get_topic_by_id(db, topic_id)


@router.put("/{topic_id}", response_model=TopicResponse, summary="Update topic (Admin only)")
def update_topic(
    topic_id: int,
    topic_in: TopicUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    return topic_service.update_topic(db, topic_id, topic_in)


@router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete topic (Admin only)")
def delete_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    topic_service.delete_topic(db, topic_id)
    return None
