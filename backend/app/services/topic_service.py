from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.topic import Topic
from app.models.subject import Subject
from app.schemas.topic import TopicCreate, TopicUpdate, TopicResponse


def create_topic(db: Session, topic_in: TopicCreate) -> Topic:
    subject = db.query(Subject).filter(Subject.id == topic_in.subject_id).first()
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subject with ID {topic_in.subject_id} not found."
        )

    existing = db.query(Topic).filter(
        Topic.subject_id == topic_in.subject_id,
        Topic.name == topic_in.name.strip()
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Topic '{topic_in.name}' already exists for subject '{subject.name}'."
        )

    topic = Topic(
        subject_id=topic_in.subject_id,
        name=topic_in.name.strip(),
        code=topic_in.code.strip() if topic_in.code else None,
        description=topic_in.description.strip() if topic_in.description else None
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic


def get_topics(
    db: Session,
    subject_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100
) -> Tuple[List[TopicResponse], int]:
    query = db.query(Topic)
    if subject_id:
        query = query.filter(Topic.subject_id == subject_id)
    total = query.count()
    topics = query.order_by(Topic.name.asc()).offset(skip).limit(limit).all()

    result = []
    for t in topics:
        resp = TopicResponse(
            id=t.id,
            subject_id=t.subject_id,
            name=t.name,
            code=t.code,
            description=t.description,
            created_at=t.created_at,
            subject_name=t.subject.name if t.subject else None
        )
        result.append(resp)
    return result, total


def get_topic_by_id(db: Session, topic_id: int) -> TopicResponse:
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")
    return TopicResponse(
        id=topic.id,
        subject_id=topic.subject_id,
        name=topic.name,
        code=topic.code,
        description=topic.description,
        created_at=topic.created_at,
        subject_name=topic.subject.name if topic.subject else None
    )


def update_topic(db: Session, topic_id: int, topic_in: TopicUpdate) -> TopicResponse:
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")

    if topic_in.name is not None:
        topic.name = topic_in.name.strip()
    if topic_in.code is not None:
        topic.code = topic_in.code.strip() if topic_in.code else None
    if topic_in.description is not None:
        topic.description = topic_in.description.strip() if topic_in.description else None

    db.commit()
    db.refresh(topic)
    return TopicResponse(
        id=topic.id,
        subject_id=topic.subject_id,
        name=topic.name,
        code=topic.code,
        description=topic.description,
        created_at=topic.created_at,
        subject_name=topic.subject.name if topic.subject else None
    )


def delete_topic(db: Session, topic_id: int) -> None:
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")
    db.delete(topic)
    db.commit()
