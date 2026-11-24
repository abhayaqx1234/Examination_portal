import httpx
import streamlit as st
from typing import Any, Dict, Optional, Tuple
from config import API_BASE_URL


def get_auth_headers() -> Dict[str, str]:
    headers = {"Content-Type": "application/json"}
    token = st.session_state.get("token")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def api_request(
    method: str,
    endpoint: str,
    json: Optional[Any] = None,
    params: Optional[Dict[str, Any]] = None,
    timeout: float = 12.0
) -> Tuple[bool, Any, Optional[str]]:
    """
    Standardized HTTP request handler communicating with FastAPI backend.
    Returns: (is_success, response_data, error_message)
    """
    url = f"{API_BASE_URL}{endpoint}"
    headers = get_auth_headers()

    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.request(
                method=method.upper(),
                url=url,
                json=json,
                params=params,
                headers=headers
            )

        if resp.status_code in (200, 201):
            return True, resp.json(), None
        elif resp.status_code == 204:
            return True, None, None
        else:
            try:
                err_detail = resp.json().get("detail", resp.text)
            except Exception:
                err_detail = resp.text
            return False, None, str(err_detail)

    except httpx.ConnectError:
        return False, None, "Cannot connect to backend server. Please verify FastAPI is running at " + API_BASE_URL
    except httpx.TimeoutException:
        return False, None, "The server took too long to respond. Connection timed out."
    except Exception as exc:
        return False, None, f"An unexpected network error occurred: {str(exc)}"
