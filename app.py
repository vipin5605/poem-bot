import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from openai import OpenAI, OpenAIError

load_dotenv(Path(__file__).with_name(".env"))

# .env currently spells the name OPENAPI_API_KEY, so accept both.
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("OPENAPI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
PORT = int(os.getenv("PORT", "8000"))
MAX_HEADING_LENGTH = 200

app = Flask(__name__)
client = OpenAI(api_key=API_KEY, timeout=60, max_retries=1) if API_KEY else None


@app.get("/")
def index():
    return render_template("index.html", max_length=MAX_HEADING_LENGTH)


@app.post("/api/poem")
def create_poem():
    data = request.get_json(silent=True)
    heading = data.get("heading") if isinstance(data, dict) else None
    if not isinstance(heading, str) or not heading.strip():
        return jsonify(error="Please enter a heading."), 400
    heading = heading.strip()
    if len(heading) > MAX_HEADING_LENGTH:
        return jsonify(error=f"Keep the heading under {MAX_HEADING_LENGTH} characters."), 400
    if client is None:
        return jsonify(error="No OpenAI API key found. Add OPENAI_API_KEY to .env and restart."), 500

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a poet. The user gives you a heading; write an original "
                        "poem of 3 to 5 short stanzas for it, in the heading's language. "
                        "Return only the poem as plain text, without the heading or Markdown."
                    ),
                },
                {"role": "user", "content": heading},
            ],
        )
    except OpenAIError as exc:
        app.logger.error("OpenAI request failed: %s", type(exc).__name__)
        code = getattr(exc, "code", None)
        status = getattr(exc, "status_code", None)
        if status == 401:
            message = "OpenAI rejected the API key. Check the key in .env."
        elif code == "insufficient_quota":
            message = "This OpenAI account has no remaining credit. Check its billing page."
        elif status == 429:
            message = "OpenAI is rate limiting requests. Try again shortly."
        else:
            message = "Could not get a poem from OpenAI. Please try again."
        return jsonify(error=message), 502

    poem = (response.choices[0].message.content or "").strip()
    if not poem:
        return jsonify(error="No poem came back. Try a different heading."), 502
    return jsonify(heading=heading, poem=poem)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PORT)
