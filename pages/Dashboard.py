"""Dashboard — quick statistics."""
import streamlit as st

import router

st.title("🏠 Dashboard")
st.caption("Overview of campus event activity")

stats = router.get_dashboard_stats()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Pending Requests", stats["pending_requests"])
col2.metric("Confirmed Events", stats["confirmed_events"])
col3.metric("Available Venues", stats["available_venues"])
col4.metric("Blocked Venues", stats["blocked_venues"])

st.divider()
st.subheader("Today's Schedule")
schedule = router.get_venue_schedule_today()
if schedule:
    st.dataframe(schedule, use_container_width=True, hide_index=True)
else:
    st.info("No events scheduled for today.")
