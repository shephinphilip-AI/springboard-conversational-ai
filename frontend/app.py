import os

import streamlit as st

from frontend.api_client import APIClient, BackendError

st.set_page_config(page_title="Springboard AI", page_icon="💬", layout="centered")
st.title("Springboard AI")
st.caption("A local-first chat powered by Ollama")

client = APIClient(os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8000"))
st.session_state.setdefault("messages", [])
st.session_state.setdefault("system_prompt", "You are a helpful AI assistant.")

with st.sidebar:
    st.header("Settings")
    try:
        backend = client.get_health()
        st.success(f"Backend: {backend['status']}")
    except BackendError as exc:
        st.error(f"Backend: {exc}")

    models, default_model = [], ""
    try:
        model_data = client.get_models()
        models = model_data["models"]
        default_model = model_data["default_model"]
        health = client.get_ollama_health()
        st.success(f"Ollama: {health['status']}")
    except BackendError as exc:
        st.error(f"Ollama: {exc}")

    names = [item["name"] for item in models]
    selected_model = (
        st.selectbox(
            "Model", names, index=names.index(default_model) if default_model in names else 0
        )
        if names
        else default_model
    )
    st.text_area("System prompt", key="system_prompt", height=120)
    temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
    max_tokens = st.slider("Maximum output tokens", 1, 512, 512, 1)
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("incomplete"):
            st.caption("Response incomplete because the request failed.")

if prompt := st.chat_input("Message Springboard AI"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    history = []
    if st.session_state.system_prompt.strip():
        history.append({"role": "system", "content": st.session_state.system_prompt.strip()})
    history.extend(
        {"role": message["role"], "content": message["content"]}
        for message in st.session_state.messages
    )
    assistant = {"role": "assistant", "content": "", "incomplete": False}
    with st.chat_message("assistant"):
        output = st.empty()
        try:
            with st.spinner("Generating response…"):
                for event, data in client.stream_chat(
                    {
                        "model": selected_model,
                        "messages": history,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                    }
                ):
                    if event == "token":
                        assistant["content"] += data.get("content", "")
                        output.markdown(assistant["content"] + "▌")
                    elif event == "error":
                        assistant["incomplete"] = True
                        st.error(data.get("message", "The response failed."))
                        break
                    elif event == "done":
                        break
            output.markdown(assistant["content"] or "(No response content)")
            if assistant["incomplete"]:
                st.caption("Response incomplete because the request failed.")
        except BackendError as exc:
            assistant["incomplete"] = True
            st.error(str(exc))
            output.markdown(assistant["content"] or "The response could not be completed.")
        st.session_state.messages.append(assistant)
