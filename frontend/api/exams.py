from typing import Tuple, Any, Optional, Dict
from api.client import api_request


def get_examinations(
    subject_id: Optional[int] = None,
    category_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    is_published: Optional[bool] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50
):
    params: Dict[str, Any] = {"skip": skip, "limit": limit}
    if subject_id:
        params["subject_id"] = subject_id
    if category_id:
        params["category_id"] = category_id
    if is_active is not None:
        params["is_active"] = is_active
    if is_published is not None:
        params["is_published"] = is_published
    if search:
        params["search"] = search
    return api_request("GET", "/examinations/", params=params)


def get_examination_by_id(exam_id: int):
    return api_request("GET", f"/examinations/{exam_id}")


def create_examination(data: dict):
    return api_request("POST", "/examinations/", json=data)


def update_examination(exam_id: int, data: dict):
    return api_request("PUT", f"/examinations/{exam_id}", json=data)


def publish_examination(exam_id: int):
    return api_request("POST", f"/examinations/{exam_id}/publish")


def delete_examination(exam_id: int):
    return api_request("DELETE", f"/examinations/{exam_id}")


def assign_students_to_exam(exam_id: int, student_ids: list):
    return api_request("POST", f"/examinations/{exam_id}/assign", json={"student_ids": student_ids})


def get_exam_assignments(exam_id: int):
    return api_request("GET", f"/examinations/{exam_id}/assignments")


def unassign_student_from_exam(exam_id: int, student_id: int):
    return api_request("DELETE", f"/examinations/{exam_id}/assign/{student_id}")


# Student examination engine endpoints
def get_student_available_exams():
    return api_request("GET", "/examinations/available")


def start_exam_attempt(exam_id: int):
    return api_request("POST", "/attempts/start", json={"exam_id": exam_id})


def save_exam_answer(attempt_id: int, question_id: int, selected_option: Optional[str], is_marked_for_review: bool = False):
    payload = {
        "question_id": question_id,
        "selected_option": selected_option,
        "is_marked_for_review": is_marked_for_review
    }
    return api_request("PUT", f"/attempts/{attempt_id}/answer", json=payload)


def submit_exam_attempt(attempt_id: int, is_timeout: bool = False):
    return api_request("POST", f"/attempts/{attempt_id}/submit", json={"is_timeout": is_timeout})


def get_attempt_status(attempt_id: int):
    return api_request("GET", f"/attempts/{attempt_id}/status")
