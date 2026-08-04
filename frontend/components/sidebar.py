"""Shared session state and sidebar helpers."""
import streamlit as st


def init_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "user_role" not in st.session_state:
        st.session_state.user_role = "Student"


def render_role_selector() -> None:
    st.session_state.user_role = st.selectbox(
        "👤 Login as",
        ["Student", "Admin"],
        index=0 if st.session_state.user_role == "Student" else 1,
    )


def is_admin() -> bool:
    return st.session_state.get("user_role") == "Admin"
