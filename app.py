import logging
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

# Locally the key comes from .env. On Streamlit Community Cloud, root-level
# secrets are exposed as environment variables.
load_dotenv(Path(__file__).with_name(".env"))

# Accept the OPENAPI_API_KEY spelling as well.
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPENAPI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_HEADING_LENGTH = 200
SYSTEM_PROMPT = (
    "You are a poet. The user gives you a heading; write an original "
    "poem of 3 to 5 short stanzas for it, in the heading's language. "
    "Return only the poem as plain text, without the heading or Markdown."
)

logger = logging.getLogger(__name__)


def write_poem(heading: str) -> str:
    client = OpenAI(api_key=API_KEY, timeout=60, max_retries=1)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": heading},
        ],
    )
    return (response.choices[0].message.content or "").strip()


def describe_error(exc: OpenAIError) -> str:
    status = getattr(exc, "status_code", None)
    if status == 401:
        return "OpenAI rejected the API key. Check the key in the app's settings."
    if getattr(exc, "code", None) == "insufficient_quota":
        return "This OpenAI account has no remaining credit. Check its billing page."
    if status == 429:
        return "OpenAI is rate limiting requests. Try again shortly."
    return "Could not get a poem from OpenAI. Please try again."


st.set_page_config(page_title="Poem Bot", page_icon="📜")
st.title("Poem Bot")

if not API_KEY:
    st.error("No OpenAI API key found. Add OPENAI_API_KEY to .env or to the app's secrets.")
    st.stop()

with st.form("poem_form"):
    heading = st.text_input(
        "Poem heading", max_chars=MAX_HEADING_LENGTH, placeholder="The last train home"
    ).strip()
    submitted = st.form_submit_button("Write poem", type="primary")

if submitted:
    if not heading:
        st.warning("Please enter a heading.")
    else:
        try:
            with st.spinner("Writing your poem…"):
                poem = write_poem(heading)
        except OpenAIError as exc:
            logger.error("OpenAI request failed: %s", type(exc).__name__)
            st.error(describe_error(exc))
        else:
            if poem:
                # st.text shows both exactly as written, with no Markdown parsing.
                st.divider()
                st.text(heading)
                st.text(poem)
            else:
                st.error("No poem came back. Try a different heading.")
