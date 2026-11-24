from typing import Tuple, Any, Optional
from api.client import api_request


def get_admin_dashboard_stats():
    return api_request("GET", "/results/admin/dashboard-stats")


def get_exam_summary(exam_id: int):
    return api_request("GET", f"/results/exam/{exam_id}/summary")


def get_student_history():
    return api_request("GET", "/results/my")


def get_result_by_id(result_id: int):
    return api_request("GET", f"/results/{result_id}")
