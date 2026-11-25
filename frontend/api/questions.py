from typing import Tuple, Any, Optional, Dict
from api.client import api_request


def get_categories():
    return api_request("GET", "/categories/")


def create_category(data: dict):
    return api_request("POST", "/categories/", json=data)


def delete_category(category_id: int):
    return api_request("DELETE", f"/categories/{category_id}")


def get_subjects(category_id: Optional[int] = None):
    params = {"category_id": category_id} if category_id else None
    return api_request("GET", "/subjects/", params=params)


def create_subject(data: dict):
    return api_request("POST", "/subjects/", json=data)


def delete_subject(subject_id: int):
    return api_request("DELETE", f"/subjects/{subject_id}")


def get_topics(subject_id: Optional[int] = None):
    params = {"subject_id": subject_id} if subject_id else None
    return api_request("GET", "/topics/", params=params)


def create_topic(data: dict):
    return api_request("POST", "/topics/", json=data)


def delete_topic(topic_id: int):
    return api_request("DELETE", f"/topics/{topic_id}")


def get_questions(
    subject_id: Optional[int] = None,
    topic_id: Optional[int] = None,
    category_id: Optional[int] = None,
    difficulty: Optional[str] = None,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50
):
    params: Dict[str, Any] = {"skip": skip, "limit": limit}
    if subject_id:
        params["subject_id"] = subject_id
    if topic_id:
        params["topic_id"] = topic_id
    if category_id:
        params["category_id"] = category_id
    if difficulty:
        params["difficulty"] = difficulty
    if search:
        params["search"] = search
    if is_active is not None:
        params["is_active"] = is_active
    return api_request("GET", "/questions/", params=params)


def get_question_by_id(question_id: int):
    return api_request("GET", f"/questions/{question_id}")


def create_question(data: dict):
    return api_request("POST", "/questions/", json=data)


def update_question(question_id: int, data: dict):
    return api_request("PUT", f"/questions/{question_id}", json=data)


def delete_question(question_id: int):
    return api_request("DELETE", f"/questions/{question_id}")


def import_online_questions(subject_id: int, topic_url_or_path: str, max_questions: int = 10):
    payload = {
        "subject_id": subject_id,
        "topic_url_or_path": topic_url_or_path,
        "max_questions": max_questions
    }
    return api_request("POST", "/questions/import-online", json=payload, timeout=60.0)
