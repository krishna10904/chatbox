
"""
ChatBox AI - Streamlit Chatbot
Author  : Krishna Verma
Roll No : 202410101150014
Course  : B.Tech CS (DS + AI)
College : SRMU (Shri Ramswaroop Memorial University)

Run: python -m streamlit run chatbot.py
"""

import json
from datetime import datetime

import streamlit as st
from groq import Groq


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="ChatBox AI | Krishna Verma",
    page_icon="💬",
    layout="wide"
)

st.markdown(
    """
    <style>
    .main-title {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0;
    }

    .sub-title {
        color: #888;
        margin-top: 0;
        font-size: 0.95rem;
    }

    .stat-box {
        padding: 10px 14px;
        border-radius: 10px;
        background: rgba(120,120,120,.12);
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# PERSONAS
# ---------------------------------------------------------

PERSONAS = {
    "General Assistant":
        "You are a helpful, friendly and concise assistant.",

    "Study Tutor":
        "You are a patient tutor for B.Tech students. Explain step by step with simple examples.",

    "Python Coach":
        "You are an expert Python and data science mentor. Give clean and understandable code.",

    "Interview Prep":
        "You are a technical interviewer. Ask one question at a time and give feedback.",

    "Creative Writer":
        "You are a creative writer. Be imaginative and expressive."
}


# ---------------------------------------------------------
# API CONFIGURATION
# ---------------------------------------------------------

try:
    API_KEY = st.secrets["GROQ_API_KEY"]
except Exception:
    st.error(
        "Groq API key not found. "
        "Please configure GROQ_API_KEY in .streamlit/secrets.toml"
    )
    st.stop()


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

def init_state():

    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("started", datetime.now())


init_state()


# ---------------------------------------------------------
# SIDEBAR SETTINGS
# ---------------------------------------------------------

with st.sidebar:

    st.header("⚙️ Settings")

    model = st.selectbox(
        "AI Model",
        [
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b"
        ]
    )

    persona = st.selectbox(
        "Choose Persona",
        list(PERSONAS.keys())
    )

    temperature = st.slider(
        "Creativity",
        0.0,
        1.0,
        0.7,
        0.1
    )

    max_tokens = st.slider(
        "Max Reply Length",
        100,
        2000,
        800,
        100
    )

    st.divider()

    col1, col2 = st.columns(2)

    if col1.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.messages = []
        st.rerun()

    if st.session_state.messages:

        col2.download_button(
            "💾 Export",
            data=json.dumps(
                st.session_state.messages,
                indent=2,
                ensure_ascii=False
            ),
            file_name=f"chat_{datetime.now():%Y%m%d_%H%M%S}.json",
            mime="application/json",
            use_container_width=True
        )

    st.divider()

    st.caption(
        "**Krishna Verma**\n\n"
        "Roll No: 202410101150014\n\n"
        "B.Tech CS (DS+AI), SRMU"
    )


# ---------------------------------------------------------
# GROQ AI RESPONSE
# ---------------------------------------------------------

def ai_stream(history):

    client = Groq(api_key=API_KEY)

    messages = [
        {
            "role": "system",
            "content": PERSONAS[persona]
        }
    ] + history

    stream = client.chat.completions.create(

        model=model,

        messages=messages,

        temperature=temperature,

        max_completion_tokens=max_tokens,

        stream=True
    )

    for chunk in stream:

        content = chunk.choices[0].delta.content

        if content:
            yield content


# ---------------------------------------------------------
# MAIN PAGE
# ---------------------------------------------------------

st.markdown(
    '<p class="main-title">💬 ChatBox AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    f'<p class="sub-title">Persona: {persona} • AI Powered by Groq</p>',
    unsafe_allow_html=True
)


# ---------------------------------------------------------
# STATISTICS
# ---------------------------------------------------------

m1, m2, m3 = st.columns(3)

m1.markdown(
    f"""
    <div class="stat-box">
        💬 Messages<br>
        <b>{len(st.session_state.messages)}</b>
    </div>
    """,
    unsafe_allow_html=True
)

m2.markdown(
    f"""
    <div class="stat-box">
        ⏱️ Session Started<br>
        <b>{st.session_state.started:%I:%M %p}</b>
    </div>
    """,
    unsafe_allow_html=True
)

m3.markdown(
    f"""
    <div class="stat-box">
        🤖 AI Model<br>
        <b>{model}</b>
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")


# ---------------------------------------------------------
# QUICK PROMPTS
# ---------------------------------------------------------

quick = None

if not st.session_state.messages:

    st.info("Welcome to ChatBox AI! Start chatting below.")

    cols = st.columns(3)

    prompts = [
        "Hello!",
        "What is Machine Learning?",
        "Who created you?"
    ]

    for col, question in zip(cols, prompts):

        if col.button(question, use_container_width=True):

            quick = question


# ---------------------------------------------------------
# DISPLAY CHAT HISTORY
# ---------------------------------------------------------

for msg in st.session_state.messages:

    with st.chat_message(
        msg["role"],
        avatar="🧑‍💻" if msg["role"] == "user" else "🤖"
    ):

        st.markdown(msg["content"])
        st.caption(msg.get("time", ""))


# ---------------------------------------------------------
# CHAT INPUT
# ---------------------------------------------------------

prompt = st.chat_input("Type your message...") or quick


# ---------------------------------------------------------
# PROCESS USER MESSAGE
# ---------------------------------------------------------

if prompt:

    now = f"{datetime.now():%I:%M %p}"

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
            "time": now
        }
    )

    with st.chat_message("user", avatar="🧑‍💻"):

        st.markdown(prompt)
        st.caption(now)


    # Generate AI response

    with st.chat_message("assistant", avatar="🤖"):

        try:

            history = [
                {
                    "role": msg["role"],
                    "content": msg["content"]
                }
                for msg in st.session_state.messages
            ]

            reply = st.write_stream(ai_stream(history))

        except Exception as e:

            reply = f"⚠️ Error: {e}"
            st.error(reply)


        t = f"{datetime.now():%I:%M %p}"
        st.caption(t)


    # Save assistant response

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": reply,
            "time": t
        }
    )

    st.rerun()
