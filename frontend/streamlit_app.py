from __future__ import annotations

import os
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="RAG Support Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.title("RAG Customer Support Assistant")
st.caption("Ask questions from your uploaded PDF knowledge base.")

question = st.text_area("Enter your question", height=140)
retrieval_count = st.sidebar.slider("Documents to retrieve", min_value=1, max_value=8, value=4)

if st.button("Submit"):
    if not question.strip():
        st.error("Please enter a question before submitting.")
    else:
        with st.spinner("Generating answer..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/ask",
                    json={"question": question, "retrieval_count": retrieval_count},
                    timeout=60,
                )
                response.raise_for_status()
                payload = response.json()
                st.success("Answer generated successfully")
                st.markdown("### Answer")
                st.write(payload.get("answer", "No answer returned."))

                sources = payload.get("sources", [])
                if sources:
                    st.markdown("### Sources")
                    for source in sources:
                        st.write(f"- {source}")
                else:
                    st.info("No sources were found for this query.")
            except requests.exceptions.RequestException as error:
                st.error("Unable to connect to the backend. Check that uvicorn is running.")
                st.write(error)
            except ValueError:
                st.error("Received unexpected data from the backend.")
