"""Maintenance page — venue maintenance overview."""
import streamlit as st

import router

st.title("🔧 Maintenance")
st.caption("Venues under renovation or disabled")

venues = router.get_venues_status()
maintenance = [v for v in venues if v["status_label"] == "Under Renovation"]
active = [v for v in venues if v["status_label"] != "Under Renovation"]

if maintenance:
    st.subheader("Under Maintenance")
    for v in maintenance:
        with st.container(border=True):
            st.write(f"**{v['name']}** — 🟠 Under Renovation")
            st.write(f"Capacity: {v['capacity']}")
else:
    st.success("No venues currently under maintenance.")

st.divider()
st.subheader("Operational Venues")
for v in active:
    st.write(f"- {v['name']} — {v['status_emoji']} {v['status_label']}")
