"""Admin Panel — quick admin actions."""
import streamlit as st

from frontend.components.sidebar import is_admin

st.title("👤 Admin Panel")

if not is_admin():
    st.warning("Please switch to **Admin** in the sidebar to access admin features.")
    st.info("Admin capabilities: Approve, Reject, Maintenance, Cancel Event")
else:
    st.success("Logged in as **Admin**")
    st.markdown(
        """
        Use the pages below for admin actions:

        | Action | Page |
        |--------|------|
        | Approve / Reject requests | 📋 Pending Requests |
        | Cancel confirmed events | ✅ Confirmed Events |
        | View venue maintenance | 🔧 Maintenance |
        | Venue availability | 🏢 Venue Status |
        """
    )
