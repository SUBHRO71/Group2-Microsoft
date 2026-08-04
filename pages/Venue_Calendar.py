"""Venue Calendar — today's bookings by venue."""
import streamlit as st

import router

st.title("📅 Venue Calendar")
st.caption("Today's bookings across all venues")

schedule = router.get_venue_schedule_today()

if schedule:
    st.dataframe(schedule, use_container_width=True, hide_index=True)
else:
    st.info("No bookings scheduled for today.")

st.divider()
st.subheader("Availability Overview")

venues = router.get_venues()
selected = st.selectbox(
    "Select a venue to see booked & free days",
    options=["All Venues"] + [v["name"] for v in venues],
)

venue_filter = None if selected == "All Venues" else selected
cal = router.get_venue_calendar(venue_filter)

col1, col2 = st.columns(2)
with col1:
    st.markdown("**🔴 Booked Days**")
    if cal["booked_days"]:
        for d in cal["booked_days"]:
            st.write(f"- {d}")
    else:
        st.write("_None in the next 14 days_")

with col2:
    st.markdown("**🟢 Free Days (suggested)**")
    if cal["free_days"]:
        for d in cal["free_days"]:
            st.write(f"- {d}")
    else:
        st.write("_No free days in range_")

if cal["bookings"]:
    st.subheader("Upcoming Bookings")
    st.dataframe(cal["bookings"], use_container_width=True, hide_index=True)
