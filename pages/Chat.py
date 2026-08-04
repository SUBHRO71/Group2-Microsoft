"""Chat Assistant — primary interaction."""
import streamlit as st

import llm

st.title("🎓 Campus Event Management Assistant")
st.caption("Book venues, check availability, and manage events through chat")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask me to book a venue, check availability, or view events..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Checking venue availability..."):
            result = llm.handle_chat(prompt)

        st.markdown(result["message"])
        if result.get("status") == "success" and "Request Created" in result.get("message", ""):
            st.success("Request submitted — pending admin approval.")
        elif result.get("status") == "error":
            st.error(result["message"])

    st.session_state.messages.append({"role": "assistant", "content": result["message"]})

if not st.session_state.messages:
    st.info(
        "**Example:** Book Seminar Hall A for an AI Workshop tomorrow "
        "from 2 PM to 5 PM for 80 students."
    )
