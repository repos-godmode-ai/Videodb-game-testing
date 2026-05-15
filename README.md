# Videodb-game-testing

## VideoDB Streamlit demo

Small web UI: paste your VideoDB API key in the page, tap **Test connection**, and see **`GET /user`** and **`GET /collection`** results.

### Install

```bash
pip install -r requirements.txt
```

### Run on your computer (browser on same machine)

```bash
python3 -m streamlit run videodb_streamlit/app.py
```

Streamlit reads `.streamlit/config.toml` (listens on **0.0.0.0:8501** so other devices on your LAN can open `http://<your-lan-ip>:8501` if your firewall allows).

### Run with a Cloudflare Quick Tunnel (open from your phone)

Quick Tunnels give a random **`https://….trycloudflare.com`** URL that forwards to your local Streamlit. Good for demos; not for production (no uptime guarantee).

```bash
chmod +x scripts/start_with_cloudflare_tunnel.sh
./scripts/start_with_cloudflare_tunnel.sh
```

Wait for the line with **`https://`…`trycloudflare.com`**, open that URL on your phone, paste your API key, submit.

Optional env vars:

- `PORT` — Streamlit port (default **8501**)
- `STREAMLIT_WAIT` — seconds to wait for Streamlit before starting the tunnel (default **4**)

### Optional: pre-fill key on the server (not for shared hosts)

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# set VIDEODB_API_KEY = "sk-..."
```

`.streamlit/secrets.toml` is gitignored.

### Security

- Do **not** commit API keys.
- Quick Tunnel URLs are **public**; anyone with the link can load your Streamlit UI until you stop the tunnel. Prefer LAN or a named Cloudflare tunnel with access policies for anything sensitive.

See also: `VIDEODB_TECHNICAL_REFERENCE.md` (if present on your branch).

---

## VideoDB · tic-tac-toe “next move” coach (gaming slice)

Small **gaming + VideoDB** demo: upload a **short video of a tic-tac-toe board**, let VideoDB **sample frames and run a visual scene index** (`index_visuals`), read the indexed text back, parse the **9-cell state**, then compute the **optimal next move** with **minimax** (standard rules: **X** plays first).

Why this game: discrete state, easy filming, and VideoDB is used for **ingest + visual indexing + retrieval** — not for training a game engine from scratch.

```bash
pip install -r requirements.txt
PYTHONPATH=. python3 -m streamlit run gaming_coach/app.py
```

The app also has a **Manual board** tab to test minimax without calling VideoDB.
