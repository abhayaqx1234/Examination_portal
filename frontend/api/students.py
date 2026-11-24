from typing import Tuple, Any, Optional, Dict
from api.client import api_request


def get_students(search: Optional[str] = None, is_active: Optional[bool] = None, skip: int = 0, limit: int = 50):
    params: Dict[str, Any] = {"skip": skip, "limit": limit}
    if search:
        params["search"] = search
    if is_active is not None:
        params["is_active"] = is_active
    return api_request("GET", "/students/", params=params)


def get_student_by_id(student_id: int):
    return api_request("GET", f"/students/{student_id}")


def create_student(data: dict):
    return api_request("POST", "/students/", json=data)


def update_student(student_id: int, data: dict):
    return api_request("PUT", f"/students/{student_id}", json=data)


def delete_student(student_id: int, hard_delete: bool = False):
    return api_request("DELETE", f"/students/{student_id}", params={"hard_delete": hard_delete})
