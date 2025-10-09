import streamlit as st
import requests

BASE_URL = "http://localhost:8000"

st.title("Welcome to Law ChatBot")

if "message" not in st.session_state:
    st.session_state.message = []

if text := st.chat_input("Ask Any Question"):
    st.session_state.message.append({"role": "user", "content": text})
    payload = {"query": text}

    try:
        response = requests.post(f"{BASE_URL}/query", json=payload)

        if response.status_code == 200:
            try:
                data = response.json()
                answer = data.get("answer", "No answer found.")
            except ValueError:
                answer = "Error: Server returned invalid JSON."
        else:
            answer = f"Error: Server responded with status code {response.status_code}"

    except Exception as e:
        answer = f"Request failed: {e}"

    st.session_state.message.append({"role": "assistant", "content": answer})

for msg in st.session_state.message:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
