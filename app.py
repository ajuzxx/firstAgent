import streamlit as st

from llm_file_assistant import ask_assistant

st.set_page_config(page_title="File Assistant", page_icon="📁")
st.title("📁 File Assistant")
st.caption("Ask questions about your files or ask the assistant to read, search, or write files.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask about files or resumes...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Working on your files..."):
            try:
                reply = ask_assistant(prompt)
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as exc:
                error_text = f"Error: {exc}"
                st.error(error_text)
                st.session_state.messages.append({"role": "assistant", "content": error_text})