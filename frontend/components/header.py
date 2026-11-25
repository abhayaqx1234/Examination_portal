import streamlit as st


def render_header():
    """
    Renders a sleek persistent navigation bar with user profile chip,
    role badge, and session controls.
    """
    user = st.session_state.get("user", {})
    role = (st.session_state.get("role") or "").lower()
    full_name = st.session_state.get("full_name") or user.get("username", "User")
    student_id = st.session_state.get("student_id")
    username = st.session_state.get("username", "")

    role_badge_class = "badge-primary" if role == "admin" else "badge-success"
    role_icon = "🏛️" if role == "admin" else "🎓"
    role_label = "ADMINISTRATOR" if role == "admin" else "CANDIDATE"

    id_chip = f"&nbsp;•&nbsp; <span style='color: #64748B; font-size: 13px;'>Roll No: <b>{student_id}</b></span>" if student_id else ""
    user_chip = f"&nbsp;•&nbsp; <span style='color: #64748B; font-size: 13px;'>@{username}</span>" if username else ""

    col_brand, col_user, col_logout = st.columns([4, 4.5, 1.5])

    with col_brand:
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 8px; padding-top: 4px;">
            <span style="font-size: 22px;">⚡</span>
            <span style="font-size: 18px; font-weight: 800; color: #1E3A8A; letter-spacing: -0.5px;">ApexExam</span>
            <span style="font-size: 11px; font-weight: 700; color: #64748B; background: #F1F5F9; padding: 2px 8px; border-radius: 9999px;">PORTAL</span>
        </div>
        """, unsafe_allow_html=True)

    with col_user:
        st.markdown(f"""
        <div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; padding-top: 6px;">
            <span style="font-size: 14px; font-weight: 600; color: #1E293B;">{full_name}</span>
            {user_chip}
            {id_chip}
            <span class='badge {role_badge_class}'>{role_icon} {role_label}</span>
        </div>
        """, unsafe_allow_html=True)

    with col_logout:
        if st.button("🚪 Logout", key="btn_global_logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    st.markdown("<div style='height: 1px; background: #E2E8F0; margin: 12px 0 20px 0;'></div>", unsafe_allow_html=True)
