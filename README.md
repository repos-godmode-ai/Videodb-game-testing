# Videodb-game-testing

VideoDB demos in one repo: **Pro FPS VOD Lab** — a Streamlit app for **Counter-Strike 2** and **VALORANT** professional *broadcast* VODs (YouTube), using VideoDB for **ingest → visual indexing → semantic moment search** plus a small **coaching-style** readout derived from indexed text.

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

1. What you type in the Streamlit sidebar  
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

## 3 · Run the Pro FPS VOD Lab (main Streamlit app)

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

**Inside the app**

| Area | What it demonstrates |
| --- | --- |
| **Featured pro VODs** | **Single-map** (~35–60 min) broadcasts, **short clips** (under ~5 min recaps), and optional **long-form** VODs — plus **indexing profile** (broadcast vs highlight clip) |
| **Index & moment search** | `collection.upload(url=…)` → `video.index_visuals` (**broadcast** or **highlight-clip** prompt) → `video.search(..., index_type=scene)` → optional **`generate_stream()`** playback |
| **Scope & limitations** | Honest framing: broadcast pixels only, not game-client telemetry |

Start with **sub-5-minute recap clips** or **single-map** VODs when testing; multi-hour “day” omnibus videos index more segments and use more credits.

Sidebar API key is optional if **`VIDEO_DB_API_KEY`** is already in the environment.

---

## 4 · Open from your phone (Cloudflare Quick Tunnel)

From repo root:

```bash
chmod +x scripts/start_with_cloudflare_tunnel.sh
PORT=8505 STREAMLIT_ENTRY=gaming_coach/app.py ./scripts/start_with_cloudflare_tunnel.sh
```

The script defaults **`STREAMLIT_ENTRY`** to **`gaming_coach/app.py`** if you omit it.

Wait for a **`https://….trycloudflare.com`** line, open it on your phone. Quick Tunnel links are **public** while running.

---

## 5 · Tests (catalog + coaching heuristics + API key resolution)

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
| `gaming_coach/app.py` | Streamlit **Pro FPS VOD Lab** |
| `gaming_coach/videodb_common.py` | Shared upload, integer time windows, index poll, scene search |
| `gaming_coach/vod_pipeline.py` | Broadcast vs **highlight-clip** prompts + indexing wrapper |
| `gaming_coach/fps_catalog.py` | Single-map URLs, **<5 min** recap clips, and optional long-form list |
| `gaming_coach/coaching_hints.py` | Keyword-based tactical focus text from indexed captions |
| `scripts/start_with_cloudflare_tunnel.sh` | Streamlit + trycloudflare |
| `tests/` | Unit tests |

---

## Security

- Do **not** commit API keys.
- Prefer LAN or a **named** Cloudflare tunnel with access control for anything sensitive.
