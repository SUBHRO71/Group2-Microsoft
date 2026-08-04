"""Campus Event Management System — Streamlit entry point."""
import streamlit as st

from backend.seed import seed_if_empty
from frontend.components.sidebar import init_session_state, render_role_selector

seed_if_empty()
init_session_state()

st.set_page_config(
    page_title="Campus Event Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

with st.sidebar:
    st.title("🎓 Campus Events")
    render_role_selector()
    st.divider()
    st.caption("Navigate using the menu above ↑")

chat_page = st.Page("pages/Chat.py", title="Chat Assistant", icon="💬", default=True)
dashboard_page = st.Page("pages/Dashboard.py", title="Dashboard", icon="🏠")
submit_page = st.Page("pages/Submit_Request.py", title="Submit Request", icon="📝")
pending_page = st.Page("pages/Pending.py", title="Pending Requests", icon="📋")
confirmed_page = st.Page("pages/Confirmed.py", title="Confirmed Events", icon="✅")
venue_page = st.Page("pages/Venue_Status.py", title="Venue Status", icon="🏢")
calendar_page = st.Page("pages/Venue_Calendar.py", title="Venue Calendar", icon="📅")
maintenance_page = st.Page("pages/Maintenance.py", title="Maintenance", icon="🔧")
admin_page = st.Page("pages/Admin_Panel.py", title="Admin Panel", icon="👤")

pg = st.navigation(
    [
        chat_page,
        dashboard_page,
        submit_page,
        pending_page,
        confirmed_page,
        venue_page,
        calendar_page,
        maintenance_page,
        admin_page,
    ]
)
pg.run()
