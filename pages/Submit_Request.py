"""Submit Request — fallback form."""
from datetime import date, time

import streamlit as st

import router
from frontend.components.notifications import show_response

st.title("📝 Submit Request")
st.caption("Manual booking form — the chat assistant is the primary way to submit requests")

venues = router.get_venues()
venue_names = [v["name"] for v in venues]

with st.form("submit_request_form"):
    title = st.text_input("Title", placeholder="AI Workshop")
    venue = st.selectbox("Venue", venue_names if venue_names else ["No venues available"])
    event_date = st.date_input("Date", value=date.today())
    col1, col2 = st.columns(2)
    start_time = col1.time_input("Start Time", value=time(14, 0))
    end_time = col2.time_input("End Time", value=time(17, 0))
    attendees = st.number_input("Attendees", min_value=1, max_value=5000, value=50)
    submitted = st.form_submit_button("Submit", use_container_width=True)

if submitted:
    if not title.strip():
        st.error("Please enter an event title.")
    else:
        result = router.create_request(
            title=title.strip(),
            venue=venue,
            event_date=event_date,
            start_time=start_time,
            end_time=end_time,
            attendees=int(attendees),
        )
        show_response(result)
