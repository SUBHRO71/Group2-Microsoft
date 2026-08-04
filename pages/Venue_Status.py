"""Venue Status page."""
import streamlit as st

import router

st.title("🏢 Venue Status")
st.caption("Real-time availability for all campus venues")

venues = router.get_venues_status()

if not venues:
    st.warning("No venues found.")
else:
    cols = st.columns(2)
    for i, v in enumerate(venues):
        with cols[i % 2]:
            with st.container(border=True):
                st.subheader(v["name"])
                st.write(f"**Capacity:** {v['capacity']}")
                st.write(f"**Status:** {v['status_emoji']} {v['status_label']}")
                if v["today_booking"]:
                    st.write(f"**Today's Booking:** {v['today_booking']}")
