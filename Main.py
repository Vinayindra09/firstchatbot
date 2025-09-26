import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv


# ---------- Setup ----------
load_dotenv()

st.set_page_config(
    page_title="Groq Chat",
    page_icon="🤖",
    layout="centered",
)

# Remove all custom background styling to keep defaults


# ---------- Helpers ----------
def get_api_key() -> str:
    """Resolve API key from environment only (no UI exposure)."""
    return os.getenv("GROQ_API_KEY", "").strip()


@st.cache_resource(show_spinner=False)
def get_client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def ensure_history() -> None:
    if "messages" not in st.session_state:
        st.session_state["messages"] = []  # list of {role, content}


def append_message(role: str, content: str) -> None:
    st.session_state["messages"].append({"role": role, "content": content})


def build_prompt_messages():
    return list(st.session_state["messages"])  # shallow copy


# ---------- Sidebar ----------
with st.sidebar:
    clear_chat = st.button("Clear chat", use_container_width=True)


# ---------- Main Header ----------
st.markdown("### 🤖 Groq Chat")

ensure_history()
if clear_chat:
    st.session_state["messages"] = []
    st.toast("Chat cleared.")


for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            st.markdown(f'<div style="color:#ffffff">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(msg["content"])


prompt = st.chat_input("Type your message...")


# ---------- Handle Submit ----------
def maybe_respond():
    api_key = get_api_key()
    if not api_key:
        st.warning("Set GROQ_API_KEY in your environment or .env file.")
        return

    client = get_client(api_key)

    try:
        with st.spinner("Thinking..."):
            messages = build_prompt_messages()
            chat_completion = client.chat.completions.create(
                messages=messages,
                model="openai/gpt-oss-120b",
            )
            reply = chat_completion.choices[0].message.content
    except Exception as e:
        reply = f"Sorry, there was an error: {e}"

    append_message("assistant", reply)

if prompt:
    append_message("user", prompt)
    with st.chat_message("user"):
        st.markdown(prompt)
    maybe_respond()
