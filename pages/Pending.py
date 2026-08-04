"""Pending Requests — admin approval workflow."""
import streamlit as st

import router
from frontend.components.notifications import show_response
from frontend.components.sidebar import is_admin

st.title("📋 Pending Requests")
st.caption("Review and approve or reject event requests")

if not is_admin():
    st.warning("Switch to **Admin** in the sidebar to approve or reject requests.")

pending = router.get_pending_requests()

if not pending:
    st.info("No pending requests.")
else:
    header = st.columns([0.5, 2, 1.5, 1, 1.5, 0.8, 0.8])
    headers = ["ID", "Title", "Venue", "Date", "Status", "Approve", "Reject"]
    for col, label in zip(header, headers):
        col.markdown(f"**{label}**")

    st.divider()

    for req in pending:
        cols = st.columns([0.5, 2, 1.5, 1, 1.5, 0.8, 0.8])
        cols[0].write(req["id"])
        cols[1].write(req["title"])
        cols[2].write(req["venue"])
        cols[3].write(req["date"])
        cols[4].write(req["status"])

        if is_admin():
            if cols[5].button("Approve", key=f"approve_{req['id']}"):
                result = router.approve_request(req["id"])
                show_response(result)
                st.rerun()
            if cols[6].button("Reject", key=f"reject_{req['id']}"):
                result = router.reject_request(req["id"])
                show_response(result)
                st.rerun()
        else:
            cols[5].write("—")
            cols[6].write("—")
