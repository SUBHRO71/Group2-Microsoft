"""Confirmed Events page."""
import streamlit as st

import router
from frontend.components.notifications import show_response
from frontend.components.sidebar import is_admin

st.title("✅ Confirmed Events")
st.caption("Upcoming approved events")

events = router.get_confirmed_events()

if not events:
    st.info("No confirmed events.")
else:
    header = st.columns([2, 1.5, 2.5, 1.5, 0.8])
    for col, label in zip(header, ["Event", "Venue", "Time", "Organizer", "Cancel"]):
        col.markdown(f"**{label}**")

    st.divider()

    for ev in events:
        cols = st.columns([2, 1.5, 2.5, 1.5, 0.8])
        cols[0].write(ev["event"])
        cols[1].write(ev["venue"])
        cols[2].write(ev["time"])
        cols[3].write(ev["organizer"])

        if is_admin():
            if cols[4].button("Cancel", key=f"cancel_{ev['id']}"):
                result = router.cancel_event(ev["id"])
                show_response(result)
                st.rerun()
        else:
            cols[4].write("—")
