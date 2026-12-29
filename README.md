# Poem Bot

Enter a heading and OpenAI writes a poem for it. Built with Streamlit.

## Run locally

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Create a `.env` file containing `OPENAI_API_KEY=your-key`, then run:

```
.venv/bin/streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. At https://share.streamlit.io, create an app from this repository, with branch `main` and main file `app.py`.
2. In the advanced settings, add this secret:

   ```
   OPENAI_API_KEY = "your-key"
   ```

3. Deploy.

`OPENAI_MODEL` is optional and defaults to `gpt-4o-mini`.
