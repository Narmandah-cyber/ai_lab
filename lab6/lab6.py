import os
import re
from dataclasses import dataclass
from typing import Optional, Dict, Any

import streamlit as st
import sympy as sp

from google import genai
from google.genai import types


# -----------------------------
# 1) Enhanced UI Styling (The "Re-skin")
# -----------------------------
def apply_custom_theme():
    st.markdown("""
        <style>
        .stApp {
            background-color: #0e1117;
            color: #e0e0e0;
        }
        [data-testid="stSidebar"] {
            background-image: linear-gradient(180deg, #1a1c24 0%, #0e1117 100%);
            border-right: 1px solid #3d4455;
        }
        .main-title {
            font-family: 'Courier New', Courier, monospace;
            color: #00ffcc;
            text-shadow: 0 0 10px #00ffcc;
            text-align: center;
            padding: 20px;
            border-bottom: 2px solid #333;
        }
        .user-bubble {
            background-color: #262730;
            border-left: 5px solid #00ffcc;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .bot-bubble {
            background-color: #161b22;
            border-right: 5px solid #ff007c;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
            border: 1px solid #30363d;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .stButton>button {
            background-color: transparent;
            color: #00ffcc;
            border: 1px solid #00ffcc;
            transition: 0.3s;
            border-radius: 20px;
            width: 100%;
        }
        .stButton>button:hover {
            background-color: #00ffcc;
            color: black;
            box-shadow: 0 0 15px #00ffcc;
        }
        .stTextInput>div>div>input {
            background-color: #0d1117;
            color: #00ffcc;
            border: 1px solid #30363d;
        }
        code {
            color: #ff007c !important;
        }
        </style>
    """, unsafe_allow_html=True)


# -----------------------------
# 2) Logic Helpers
# -----------------------------
def _init_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "show_steps" not in st.session_state:
        st.session_state.show_steps = True
    if "model" not in st.session_state:
        st.session_state.model = "gemini-2.5-flash"


@dataclass
class SolveResult:
    ok: bool
    final_answer: str
    steps: str = ""


def gemini_solve_math(problem_text: str, model: str) -> SolveResult:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return SolveResult(ok=False, final_answer="Error: GEMINI_API_KEY is not set.")

    try:
        client = genai.Client(api_key=api_key, http_options=types.HttpOptions(api_version="v1alpha"))

        # This prompt forces the "Detailed Ordered Explanations"
        prompt = (
            "Чи математикийн багш. Бодлогыг маш тодорхой, алхам алхмаар бодож тайлбарла. "
            "Тайлбар бүрийг 1., 2., 3. гэж дугаарлан шинэ мөрөөс эхэлж бич. "
            "Хамгийн сүүлд нь ганц мөрөнд 'FINAL: <хариу>' гэж бичээрэй.\n\n"
            f"Бодлого: {problem_text}"
        )

        resp = client.models.generate_content(model=model, contents=prompt)
        text = (getattr(resp, "text", "") or "").strip()

        final = "Тодорхойгүй"
        for line in text.splitlines()[::-1]:
            if "FINAL:" in line:
                final = line.split("FINAL:", 1)[1].strip()
                break

        return SolveResult(ok=True, final_answer=final, steps=text)
    except Exception as e:
        return SolveResult(ok=False, final_answer=f"API Error: {str(e)}")


# -----------------------------
# 3) Main UI Application
# -----------------------------
def main():
    st.set_page_config(page_title="NEON MATH ENGINE", page_icon="⚡", layout="wide")
    apply_custom_theme()
    _init_state()

    st.markdown('<h1 class="main-title">⚡ NEON MATH ENGINE v2.0</h1>', unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("### 🛠 SYSTEM CONFIG")
        st.session_state.model = st.selectbox(
            "Select AI Core",
            options=["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash-001"],
            label_visibility="collapsed"
        )
        st.session_state.show_steps = st.toggle("Detailed Processing Logs", value=True)

        st.markdown("---")
        if st.button("DIAGNOSTIC TEST"):
            api_key = os.getenv("GEMINI_API_KEY", "").strip()
            if api_key:
                st.success("API Link: ACTIVE")
            else:
                st.error("API Link: OFFLINE")

    # Display Chat
    for msg in st.session_state.messages:
        role_class = "user-bubble" if msg["role"] == "user" else "bot-bubble"
        st.markdown(f'<div class="{role_class}">{msg["content"]}</div>', unsafe_allow_html=True)

    # Input Logic
    prompt = st.chat_input("Enter your mathematical problem...")

    if prompt:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Force rerun to show user message while processing
        st.rerun()

    # Process if last message is from user
    if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
        user_query = st.session_state.messages[-1]["content"]

        with st.spinner("Analyzing Matrix & Computing..."):
            # We skip local Python solving to force Gemini's detailed explanation
            res = gemini_solve_math(user_query, st.session_state.model)

            if res.ok:
                # Format the response
                if st.session_state.show_steps:
                    formatted_res = f"{res.steps}"
                else:
                    formatted_res = f"**RESULT:** {res.final_answer}"
            else:
                formatted_res = f"⚠️ {res.final_answer}"

        st.session_state.messages.append({"role": "assistant", "content": formatted_res})
        st.rerun()


if __name__ == "__main__":
    main()