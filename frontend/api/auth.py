from typing import Tuple, Any, Optional
from api.client import api_request


def login(username_or_email: str, password: str) -> Tuple[bool, Any, Optional[str]]:
    payload = {"username_or_email": username_or_email, "password": password}
    return api_request("POST", "/auth/login", json=payload)


def get_current_user() -> Tuple[bool, Any, Optional[str]]:
    return api_request("GET", "/auth/me")
