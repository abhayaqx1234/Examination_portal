import streamlit as st

def render_header():
    """Renders persistent user identity header with role indicator and logout button."""
    user = st.session_state.get("user", {})
    role = st.session_state.get("role", "")
    full_name = st.session_state.get("full_name") or user.get("username", "User")

    col1, col2 = st.columns([8, 2])
    with col1:
        st.markdown(
            f"**Logged in as:** `{full_name}` &nbsp; | &nbsp; "
            f"**Role:** <span class='badge badge-info'>{role.upper()}</span>",
            unsafe_allow_html=True
        )
    with col2:
        if st.button("🚪 Logout", key="btn_global_logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    st.divider()
