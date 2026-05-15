# Videodb-game-testing

VideoDB demos in one repo: **VideoDB AI lab** (multi-tab Streamlit: tic-tac-toe, RPS, visual search, quick stream) plus a small **API key checker**.

---

## VideoDB Skills + console (recommended setup)

Use the same workflow as [VideoDB Skills](https://github.com/video-db/skills):

```bash
npx skills add video-db/skills
```

In **Claude Code**: run **`/videodb setup`** so the agent can install the SDK and verify your key. In **Cursor** / other agents, ask to **set up VideoDB** per the Skills README.

- Get / manage keys: **[console.videodb.io](https://console.videodb.io/)**
- Docs: **[docs.videodb.io](https://docs.videodb.io/)**

This repo reads the API key from (in order):

1. What you type in the Streamlit sidebar / form  
2. **`.streamlit/secrets.toml`** — use **`VIDEO_DB_API_KEY`** (matches Skills) or legacy **`VIDEODB_API_KEY`**  
3. **Environment** — **`VIDEO_DB_API_KEY`** (matches `videodb.connect()` with no args) or **`VIDEODB_API_KEY`**  
4. **`.env`** in the project root (loaded automatically if `python-dotenv` is installed)

---

## 1 · Install

```bash
cd Videodb-game-testing   # repo root
pip install -r requirements.txt
```

Python **3.10+** recommended (Skills require **3.9+**).

---

## 2 · API key

Pick one:

- **Environment (Skills default):** `export VIDEO_DB_API_KEY='sk-…'`
- **`.env`** in repo root: `VIDEO_DB_API_KEY=sk-…` (keep `.env` out of git; it is listed in `.gitignore`)
- **Streamlit secrets:**  
  `cp .streamlit/secrets.toml.example .streamlit/secrets.toml`  
  then set **`VIDEO_DB_API_KEY`**

Never commit real keys.

---

## 3 · Run the VideoDB AI lab (main Streamlit app)

```bash
chmod +x scripts/run_gaming_coach.sh
./scripts/run_gaming_coach.sh
```

Opens **http://localhost:8505** by default (`PORT` env overrides, e.g. `PORT=8600 ./scripts/run_gaming_coach.sh`).

Manual equivalent:

```bash
export PYTHONPATH="$(pwd)"
python3 -m streamlit run gaming_coach/app.py --server.address 0.0.0.0 --server.port 8505
```

**Tabs inside the app**

| Tab | What it demonstrates |
| --- | --- |
| **Tic-tac-toe coach** | `upload` → `index_visuals` → `get_scene_index` → parse `BOARD=` → **minimax** next move |
| **Rock / paper / scissors** | Same visual index path with a **`GESTURE=`** line → simple **counter** suggestion |
| **Visual moment search** | General scene index → **`search`** (`index_type=scene`) with your natural-language query |
| **Quick stream URL** | `upload` → **`generate_stream()`** — fastest ingest / playback sanity check |

Sidebar API key is optional if **`VIDEO_DB_API_KEY`** is already in the environment.

---

## 4 · Run the API connection checker (optional)

```bash
chmod +x scripts/run_api_demo.sh
./scripts/run_api_demo.sh
```

Default **http://localhost:8501** (`PORT` overrides).

---

## 5 · Open from your phone (Cloudflare Quick Tunnel)

From repo root:

```bash
chmod +x scripts/start_with_cloudflare_tunnel.sh
```

**Gaming coach:**

```bash
PORT=8505 STREAMLIT_ENTRY=gaming_coach/app.py ./scripts/start_with_cloudflare_tunnel.sh
```

**API demo:**

```bash
PORT=8501 STREAMLIT_ENTRY=videodb_streamlit/app.py ./scripts/start_with_cloudflare_tunnel.sh
```

Wait for a **`https://….trycloudflare.com`** line, open it on your phone. Quick Tunnel links are **public** while running.

---

## 6 · Tests (logic + “no API key” guard)

```bash
export PYTHONPATH="$(pwd)"
python3 -m pytest -q tests/
```

Live VideoDB upload/index is **not** run in CI (requires a real API key).

---

## Project layout

| Path | Purpose |
|------|--------|
| `videodb_env.py` | Resolve **`VIDEO_DB_API_KEY`** / **`VIDEODB_API_KEY`**, optional `.env` load |
| `gaming_coach/app.py` | Streamlit **AI lab** (all tabs) |
| `gaming_coach/videodb_common.py` | Shared upload, integer time windows, index poll, scene search |
| `gaming_coach/videodb_ttt.py` | Tic-tac-toe prompt + parse |
| `gaming_coach/videodb_rps.py` | RPS prompt + parse |
| `gaming_coach/videodb_moments.py` | Generic visual index + semantic search |
| `gaming_coach/videodb_quick.py` | Upload + stream URL |
| `gaming_coach/ttt_logic.py` | Board parse + minimax |
| `gaming_coach/rps_logic.py` | Gesture parse + counter |
| `videodb_streamlit/app.py` | Minimal `/user` + `/collection` check |
| `scripts/start_with_cloudflare_tunnel.sh` | Streamlit + trycloudflare |
| `tests/` | Unit tests |

---

## Security

- Do **not** commit API keys.
- Prefer LAN or a **named** Cloudflare tunnel with access control for anything sensitive.
