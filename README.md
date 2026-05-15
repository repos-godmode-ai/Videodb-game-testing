# Videodb-game-testing

## VideoDB Streamlit demo

Minimal UI to verify your [VideoDB](https://videodb.io/) API key against `GET /user` and `GET /collection`.

### Setup

```bash
pip install -r requirements.txt
```

Optional: copy secrets template (file is gitignored):

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Edit and set VIDEODB_API_KEY = "sk-..."
```

Or export `VIDEODB_API_KEY`, or paste the key in the app.

### Run

```bash
python3 -m streamlit run videodb_streamlit/app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

### Security

Never commit API keys. If a key was shared in chat or committed by mistake, **revoke it in the console** and create a new one.

See also: `VIDEODB_TECHNICAL_REFERENCE.md` for API overview.
