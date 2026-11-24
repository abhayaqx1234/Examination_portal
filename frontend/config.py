import os
import streamlit as st

# API Base URL - reads from environment or Streamlit secrets, falls back to local FastAPI server
try:
    API_BASE_URL = st.secrets.get("API_BASE_URL", os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api/v1"))
except Exception:
    API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api/v1")

# Clean trailing slashes
API_BASE_URL = API_BASE_URL.rstrip("/")

APP_TITLE = "ApexExam | Online Examination Portal"
PAGE_ICON = "📝"

# Design Palette (Navy Blue & Subtle Slate Theme)
COLOR_PRIMARY = "#1E3A8A"     # Deep Navy
COLOR_SECONDARY = "#2563EB"   # Royal Blue
COLOR_ACCENT = "#38BDF8"      # Light Cyan Accent
COLOR_SUCCESS = "#10B981"     # Emerald Green
COLOR_WARNING = "#F59E0B"     # Amber
COLOR_DANGER = "#EF4444"      # Crimson Red
COLOR_PURPLE = "#8B5CF6"      # Violet (Mark for Review)
COLOR_NEUTRAL = "#64748B"     # Slate Gray
COLOR_BG = "#F8FAFC"          # Slate 50
