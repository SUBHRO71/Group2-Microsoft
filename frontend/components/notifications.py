"""Display backend response as Streamlit notification."""
import streamlit as st


def show_response(result: dict) -> None:
    """Show st.success or st.error based on backend status."""
    status = result.get("status", "error")
    message = result.get("message", "Something went wrong.")
    if status == "success":
        st.success(message)
    else:
        st.error(message)
