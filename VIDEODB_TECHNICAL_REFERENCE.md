# VideoDB — Technical Reference for Engineers

This document summarizes [VideoDB](https://videodb.io/) (the product), how developers integrate it, and the **REST API surface** as published in the official docs as of **May 2026**. Primary sources: [videodb.io](https://videodb.io/), [docs.videodb.io](https://docs.videodb.io/), and the machine-readable doc index [`https://docs.videodb.io/llms.txt`](https://docs.videodb.io/llms.txt).

---

## 1. What VideoDB Is

VideoDB is a **hosted “perception layer”** for AI systems: it ingests continuous and file-based **video, audio, and images**, runs **server-side** processing (transcode, transcription, multimodal indexing, search, programmatic editing, generation), and exposes results to applications through **REST APIs**, **WebSockets**, and **official SDKs** (Python and Node).

The product narrative on the marketing site is **See → Understand → Act**:

| Stage | Meaning |
| --- | --- |
| **See** | Ingest media: files/URLs/YouTube, RTSP/RTMP-style live streams, desktop capture (Capture SDK on macOS/Windows), meeting bots, etc. |
| **Understand** | Structure the signal: transcripts, spoken-word semantic indexes, visual/scene indexes driven by prompts, real-time “context stream” payloads. |
| **Act** | Query/search/compile timelines, export clips, dub/translate, run AI generation, fire **events** and **alerts** (webhooks / WebSocket channels). |

VideoDB is **not** a generic vector database; it is a **video-centric platform** that combines storage, streaming URLs (e.g. HLS), indexing, and workflow APIs so agents and apps avoid stitching FFmpeg, object storage, ASR, and frame pipelines by hand.

---

## 2. Core URLs and Environments

| Environment | Base URL |
| --- | --- |
| Production API | `https://api.videodb.io` |
| Staging API (named in OpenAPI blocks in docs) | `https://staging-api.videodb.io` |
| Console (accounts, API keys, billing) | `https://console.videodb.io` |
| Documentation | `https://docs.videodb.io` |
| Doc index for tools / LLMs | `https://docs.videodb.io/llms.txt` |
| Labs | `https://labs.videodb.io` |

**WebSockets** for collection-scoped real-time updates are obtained via the REST endpoint documented as returning a URL such as `wss://ws.videodb.io/...` (temporary; reconnect on drop). Real-time **AI context** (transcript chunks, index summaries, alerts) is delivered over that channel when pipelines are started with a `ws_connection_id` / `connectionId`.

---

## 3. Authentication and Request Shape

### API key

- Send the API key on **every** mutating and data request as header: **`x-access-token: <api_key>`** (docs show `sk-...` style keys).
- Example:

```bash
curl -H "x-access-token: your_api_key" https://api.videodb.io/collection
```

### Environment variables (SDKs / examples)

- Quickstart and Python examples commonly use **`VIDEODB_API_KEY`**.
- The **Agent Skills** doc also references **`VIDEO_DB_API_KEY`** for shell-oriented setups. Align with whichever wrapper you use; the wire format is always `x-access-token`.

### JSON envelope

Documented responses generally follow:

```json
{
  "success": true,
  "data": { }
}
```

### HTTP errors (from API introduction)

| Code | Meaning |
| --- | --- |
| `400` | Invalid parameters |
| `401` | Missing/invalid API key |
| `404` | Resource not found |
| `429` | Rate limited |
| `500` | Server error |

Some RTStream operations also document **`402`** (insufficient credits) in OpenAPI snippets.

---

## 4. How Applications Use VideoDB

### 4.1 Official SDKs (recommended integration path)

Install:

```bash
pip install videodb
```

```bash
npm install videodb
```

Connect (Python):

```python
import videodb
conn = videodb.connect()  # uses VIDEODB_API_KEY from environment
coll = conn.get_collection()
```

Connect (Node):

```javascript
import { connect } from 'videodb';
const conn = connect({ apiKey: process.env.VIDEODB_API_KEY });
```

Typical **file / URL ingest → stream URL → index → search** flow (from quickstart):

```python
video = coll.upload(url="https://www.youtube.com/watch?v=WDv4AWk0J3U")
stream_url = video.generate_stream()  # HLS-style playback URL
video.index_audio(prompt="Extract key topics, decisions, and action items")
results = video.search("What are the key benefits?")
for shot in results.shots:
    print(f"{shot.start}s - {shot.end}s: {shot.text}")
results.play()
```

Visual indexing + scene search:

```python
video.index_visuals(prompt="Identify key moments and activities")
results = video.search("person entering the room", index_type="scene")
results.play()
```

### 4.2 Real-time RTStreams + WebSocket listener

Pattern from the quickstart:

1. `GET` WebSocket URL for the collection → connect WebSocket → obtain **`connection_id`** (handshake id used by APIs as `ws_connection_id` / `socketId`).
2. `POST /rtstream/` to connect RTSP or YouTube with `collection_id`, optional `store`, `enable_transcript`, `media_types`, `sample_rate`, and **`ws_connection_id`** to route events.
3. Start **transcription** and **indexing** pipelines on the stream objects (SDK: `start_transcript`, `index_audio`, `index_visuals` with `batch_config` windows).
4. Consume messages on channels such as **`transcript`**, **`index`** (with `index_type` visual/audio), and **`alert`**.

Example payload shapes (from docs / marketing):

```json
{"type": "transcript", "text": "Let's schedule the meeting for Thursday", "is_final": true}
```

```json
{"type": "index", "index_type": "visual", "text": "User is viewing a Slack conversation with 3 unread messages"}
```

```json
{"type": "alert", "label": "sensitive_content", "triggered": true, "confidence": 0.92}
```

Public demo RTSP endpoints used in quickstart (OpenClaw showcase):

- `rtsp://matrix.videodb.io:8554/audio`
- `rtsp://matrix.videodb.io:8554/screen`

### 4.3 Capture SDK (desktop)

For **desktop screen + mic + system audio**, VideoDB documents a **`CaptureClient`** (Python) using a **`session_token`** and **`capture_session_id`**, with channel objects (`mics`, `displays`, `system_audio`) and `start_session(...)`. Deep dive: [Capture SDK docs](https://docs.videodb.io/pages/ingest/capture-sdks/overview).

### 4.4 Agent Skills (Claude Code, Codex, Cursor)

Install:

```bash
npx skills add video-db/skills
```

Skills expose **See / Understand / Act** as invocable capabilities (upload, capture, search, edit, stream, alerts) without agents re-implementing REST orchestration. Optional Claude Code marketplace install is documented on the Agent Skills page.

---

## 5. REST API — Endpoint Catalog

**Base URL:** `https://api.videodb.io`

The table below lists **HTTP method + path** pairs extracted from the **OpenAPI fragments** embedded across official API reference pages (see [`llms.txt`](https://docs.videodb.io/llms.txt)). Path parameters use `{name}` notation.

> **Note:** Each doc page carries a partial OpenAPI document; for schema-level request/response models, open the specific page in the API reference. This table is the **routing map** engineers use for service design, proxies, and SDK maintenance.

### 5.1 Service root and utilities

| Method | Path |
| --- | --- |
| `GET` | `/` |
| `POST` | `/chat/completions` |
| `GET` | `/async-response/{response_id}` |

### 5.2 User and API keys

| Method | Path |
| --- | --- |
| `GET` | `/user` |
| `GET` | `/user/api_key` |
| `POST` | `/user/api_key` |
| `DELETE` | `/user/api_key/{api_key}` |
| `PUT` | `/user/api-key-collections` |

### 5.3 Collections, upload, search

| Method | Path |
| --- | --- |
| `GET` | `/collection` |
| `POST` | `/collection` |
| `GET` | `/collection/{collection_id}` |
| `PATCH` | `/collection/{collection_id}` |
| `DELETE` | `/collection/{collection_id}` |
| `GET` | `/collection/{collection_id}/upload_url` |
| `POST` | `/collection/{collection_id}/upload` |
| `GET` | `/collection/{collection_id}/websocket` |
| `POST` | `/collection/{collection_id}/search/` |
| `POST` | `/collection/{collection_id}/search/title/` |
| `POST` | `/collection/{collection_id}/search/web/` |

### 5.4 Cross-collection assets

| Method | Path |
| --- | --- |
| `GET` | `/assets` |

### 5.5 Videos — core, streaming, indexing, scenes, workflows

| Method | Path |
| --- | --- |
| `GET` | `/video/` |
| `GET` | `/video/{video_id}` |
| `PATCH` | `/video/{video_id}` |
| `DELETE` | `/video/{video_id}` |
| `DELETE` | `/video/{video_id}/storage/` |
| `POST` | `/video/{video_id}/stream/` |
| `GET` | `/video/{video_id}/thumbnail/` |
| `POST` | `/video/{video_id}/thumbnail/` |
| `GET` | `/video/{video_id}/thumbnails/` |
| `POST` | `/video/{video_id}/transcription/` |
| `GET` | `/video/{video_id}/transcription/` |
| `POST` | `/video/{video_id}/index/` |
| `POST` | `/video/{video_id}/index/delete` |
| `GET` | `/video/{video_id}/index/` |
| `POST` | `/video/{video_id}/index/scene/` |
| `GET` | `/video/{video_id}/index/scene/` |
| `GET` | `/video/{video_id}/index/scene/{scene_index_id}` |
| `DELETE` | `/video/{video_id}/index/scene/{scene_index_id}` |
| `POST` | `/video/{video_id}/search/` |
| `POST` | `/video/{video_id}/scenes/` |
| `GET` | `/video/{video_id}/scenes/` |
| `GET` | `/video/{video_id}/scenes/{scene_collection_id}/` |
| `PATCH` | `/video/{video_id}/scenes/{scene_collection_id}/` |
| `DELETE` | `/video/{video_id}/scenes/{scene_collection_id}/` |
| `POST` | `/video/{video_id}/scene/{scene_id}/describe/` |
| `POST` | `/video/{video_id}/frame/{frame_id}/describe/` |
| `POST` | `/video/{video_id}/clip` |
| `POST` | `/video/{video_id}/reframe` |
| `GET` | `/video/{video_id}/reframe/{reframe_id}` |
| `POST` | `/video/{video_id}/workflow/` |
| `POST` | `/collection/{collection_id}/video/{video_id}/translate` |

### 5.6 Audio

| Method | Path |
| --- | --- |
| `GET` | `/audio/` |
| `GET` | `/audio/{audio_id}` |
| `PATCH` | `/audio/{audio_id}` |
| `DELETE` | `/audio/{audio_id}` |
| `POST` | `/audio/{audio_id}/generate_url` |
| `POST` | `/audio/{audio_id}/transcription/` |
| `GET` | `/audio/{audio_id}/transcription/` |

### 5.7 Images

| Method | Path |
| --- | --- |
| `GET` | `/image/` |
| `GET` | `/image/{image_id}` |
| `PATCH` | `/image/{image_id}` |
| `DELETE` | `/image/{image_id}` |
| `POST` | `/image/{image_id}/generate_url` |

### 5.8 AI generation (collection-scoped)

| Method | Path |
| --- | --- |
| `POST` | `/collection/{collection_id}/generate/audio/` |
| `POST` | `/collection/{collection_id}/generate/image/` |
| `POST` | `/collection/{collection_id}/generate/text/` |
| `POST` | `/collection/{collection_id}/generate/video/` |
| `POST` | `/collection/{collection_id}/generate/video/dub` |

### 5.9 Timeline, compile, editor, transcode, downloads

| Method | Path |
| --- | --- |
| `POST` | `/timeline` |
| `POST` | `/timeline_v2` |
| `POST` | `/timeline_v2/download` |
| `POST` | `/compile/` |
| `POST` | `/editor` |
| `POST` | `/editor/download` |
| `POST` | `/transcode` |
| `GET` | `/transcode/{job_id}` |
| `POST` | `/download` |
| `GET` | `/download` |
| `GET` | `/download/{download_id}` |
| `POST` | `/download/{download_id}` |
| `DELETE` | `/download` |

### 5.10 Meetings

| Method | Path |
| --- | --- |
| `POST` | `/collection/{collection_id}/meeting/record` |
| `GET` | `/collection/{collection_id}/meeting/{bot_id}` |
| `GET` | `/video/{video_id}/meeting` |

### 5.11 Capture sessions

| Method | Path |
| --- | --- |
| `POST` | `/collection/{collection_id}/capture/session` |
| `GET` | `/collection/{collection_id}/capture/session` |
| `GET` | `/collection/{collection_id}/capture/session/{session_id}` |
| `POST` | `/capture/session/token` |
| `POST` | `/capture/session/start` |
| `POST` | `/capture/session/{streaming_session_id}/stop` |
| `GET` | `/capture/session/{streaming_session_id}` |

### 5.12 RTStream — live streams, transcription, scene indexes, search, export, events

| Method | Path |
| --- | --- |
| `POST` | `/rtstream/` |
| `GET` | `/rtstream/` |
| `GET` | `/rtstream/{stream_id}/` |
| `PATCH` | `/rtstream/{stream_id}/` |
| `PATCH` | `/rtstream/{stream_id}/status/` |
| `GET` | `/rtstream/{stream_id}/stream` |
| `POST` | `/rtstream/{stream_id}/export` |
| `POST` | `/rtstream/{stream_id}/transcription/` |
| `GET` | `/rtstream/{stream_id}/transcription/` |
| `GET` | `/rtstream/{stream_id}/transcription/status` |
| `POST` | `/rtstream/{stream_id}/index/scene` |
| `GET` | `/rtstream/{stream_id}/index/scene` |
| `GET` | `/rtstream/{stream_id}/index/scene/{scene_index_id}` |
| `PATCH` | `/rtstream/{stream_id}/index/scene/{scene_index_id}` |
| `PATCH` | `/rtstream/{stream_id}/index/scene/{scene_index_id}/status` |
| `POST` | `/rtstream/{stream_id}/search` |
| `GET` | `/rtstream/{stream_id}/index/{scene_index_id}` |
| `GET` | `/rtstream/{stream_id}/index/{scene_index_id}/alert` |
| `POST` | `/rtstream/{stream_id}/index/{scene_index_id}/alert` |
| `PATCH` | `/rtstream/{stream_id}/index/{scene_index_id}/alert/{alert_id}/status` |
| `POST` | `/rtstream/event` |
| `GET` | `/rtstream/event` |

### 5.13 Billing

| Method | Path |
| --- | --- |
| `POST` | `/billing/checkout` |
| `POST` | `/billing/topup` |
| `GET` | `/billing/checkouts` |
| `GET` | `/billing/invoices` |
| `GET` | `/billing/usage` |
| `GET` | `/billing/auto_recharge` |
| `POST` | `/billing/auto_recharge` |

---

## 6. Conceptual Data Model (IDs and scopes)

From docs and OpenAPI examples:

- **Collections** organize media; each account has a **`default`** collection; additional collections may use ids with prefix **`c-`**.
- **Videos** use ids like **`v-...`** in prose/examples.
- **RTStreams** use ids like **`rts-...`**, with `status` in `{connected, stopped}` in examples.
- **Scene / spoken-word indexes** are first-class resources with their own ids for PATCH/DELETE/status operations.
- **Events & alerts** tie **detection prompts** to delivery surfaces (WebSocket channel `alert`, or webhook URL in SDK examples).

---

## 7. Documentation and Example Resources (Curated Index)

The authoritative **full list** of pages is in [`llms.txt`](https://docs.videodb.io/llms.txt). Below is a **grouped map** so you can navigate by role.

### 7.1 Getting started

- [Welcome / platform overview](https://docs.videodb.io/)
- [Quickstart](https://docs.videodb.io/pages/getting-started/quickstart)
- [Python SDK](https://docs.videodb.io/pages/getting-started/python)
- [Node SDK](https://docs.videodb.io/pages/getting-started/node)
- [Agent Skills](https://docs.videodb.io/pages/getting-started/agent-skills)

### 7.2 Product guides (See / Understand / Act)

- [Generative media overview](https://docs.videodb.io/pages/act/generative-media/index.md)
- [Translation and dubbing](https://docs.videodb.io/pages/act/generative-media/translation-and-dubbing.md)
- [Alerts and callbacks](https://docs.videodb.io/pages/act/live-action/alerts-and-callbacks.md)
- [Event detection patterns](https://docs.videodb.io/pages/act/live-action/event-detection-patterns.md)

### 7.3 API reference (REST)

- [API introduction](https://docs.videodb.io/api-reference/introduction.md) — base URL, auth header, error table, SDK install.
- Domain indexes: [Authentication](https://docs.videodb.io/api-reference/authentication/index.md), [Collections](https://docs.videodb.io/api-reference/collections/index.md), [Videos](https://docs.videodb.io/api-reference/videos/index.md), [RTStream](https://docs.videodb.io/api-reference/rtstream/index.md), [Capture](https://docs.videodb.io/api-reference/capture/index.md), [Timeline](https://docs.videodb.io/api-reference/timeline/index.md), [Generation](https://docs.videodb.io/api-reference/generation/index.md), [Billing](https://docs.videodb.io/api-reference/billing/index.md), [Utilities](https://docs.videodb.io/api-reference/utilities/index.md), [Assets](https://docs.videodb.io/api-reference/assets/index.md), [Editor](https://docs.videodb.io/api-reference/editor/index.md), [Downloads](https://docs.videodb.io/api-reference/downloads/index.md), [Meeting](https://docs.videodb.io/api-reference/meeting/index.md), [Audio](https://docs.videodb.io/api-reference/audio/index.md), [Images](https://docs.videodb.io/api-reference/images/index.md), [Transcode](https://docs.videodb.io/api-reference/transcode/index.md).

### 7.4 Examples & tutorials (by theme)

**AI copilots / desktop & agents**

- [Overview](https://docs.videodb.io/examples-and-tutorials/ai-copilots/index.md)
- [Pair Programmer](https://docs.videodb.io/examples-and-tutorials/ai-copilots/pair-programmer.md) — repo: `https://github.com/video-db/pair-programmer`
- [Meeting Copilot](https://github.com/video-db/meeting-copilot) (linked from marketing site)
- [Bloom](https://docs.videodb.io/examples-and-tutorials/ai-copilots/bloom.md) — `https://github.com/video-db/bloom`
- [Call.md](https://docs.videodb.io/examples-and-tutorials/ai-copilots/call-md.md)
- [Focusd](https://docs.videodb.io/examples-and-tutorials/ai-copilots/focusd.md)
- [OpenClaw Monitoring](https://docs.videodb.io/examples-and-tutorials/ai-copilots/openclaw-monitoring.md) — `https://github.com/video-db/openclaw-monitoring`

**Video RAG / search**

- [Overview](https://docs.videodb.io/examples-and-tutorials/video-rag/index.md)
- [Multimodal search](https://docs.videodb.io/examples-and-tutorials/video-rag/multimodal-search.md)
- [Keyword search](https://docs.videodb.io/examples-and-tutorials/video-rag/keyword-search.md)
- [Conference slides use case](https://docs.videodb.io/examples-and-tutorials/video-rag/use-case-conference-slides.md)
- [NFL case study](https://docs.videodb.io/examples-and-tutorials/video-rag/case-study-nfl.md)

**Live intelligence / cameras**

- [Overview](https://docs.videodb.io/examples-and-tutorials/live-intelligence/index.md)
- [Intrusion detection](https://docs.videodb.io/examples-and-tutorials/live-intelligence/intrusion-detection.md)
- [Traffic / road monitoring examples](https://docs.videodb.io/examples-and-tutorials/live-intelligence/road-monitoring.md) and related pages in the same section of `llms.txt`.

**Content factory / generative video**

- [Overview](https://docs.videodb.io/examples-and-tutorials/content-factory/index.md)
- [Faceless video creator](https://docs.videodb.io/examples-and-tutorials/content-factory/faceless-video-creator.md)
- [Dubbing](https://docs.videodb.io/examples-and-tutorials/content-factory/dubbing.md)
- [Voice cloning / voiceovers](https://docs.videodb.io/examples-and-tutorials/content-factory/voice-cloning.md)

**Programmatic editing**

- [Overview](https://docs.videodb.io/examples-and-tutorials/programmatic-editing/index.md)
- [Dynamic streams / ads / overlays](https://docs.videodb.io/examples-and-tutorials/programmatic-editing/dynamic-streams.md)

**Safety & compliance**

- [Overview](https://docs.videodb.io/examples-and-tutorials/safety-compliance/index.md)
- [Content moderation](https://docs.videodb.io/examples-and-tutorials/safety-compliance/remove-content.md)

### 7.5 External GitHub samples cited in docs

- [videodb-capture-quickstart](https://github.com/video-db/videodb-capture-quickstart) (OpenClaw “try without setup” example)
- [Director](https://github.com/video-db/Director) (developer tooling / framework linked from marketing footer)

---

## 8. Security, Compliance, and Enterprise Positioning

From the public site (high level, not a substitute for legal review):

- SOC 2 Type II attested, GDPR-aligned, HIPAA-ready positioning; ISO 27001 referenced.
- EU or US data residency options marketed at enterprise tier.
- Legal hub: DPA, terms, privacy, security pages linked from `videodb.io`.

---

## 9. Mental Model for This Repository

If you are integrating VideoDB into **this** codebase:

1. Treat **`https://api.videodb.io`** as the upstream unless you explicitly target staging.
2. Keep secrets in environment variables; **never** commit API keys.
3. Prefer the **SDK** for ergonomics (upload helpers, object wrappers for `search`, `play`, stream URL generation).
4. For **live** desktop or RTSP use cases, plan for **WebSocket** connectivity, backoff/reconnect, and persistence flags (`store`) where you need DVR-style exports (`POST /rtstream/{stream_id}/export`).
5. Use **`llms.txt`** as the sitemap when you need the latest page set; VideoDB ships docs as markdown endpoints.

---

## 10. Changelog of This File

- **2026-05-15** — Initial consolidated reference from public docs and automated extraction of OpenAPI path/method pairs embedded in API reference pages.

---

*Disclaimer: This file is a synthesis for engineers working in this repo. For authoritative schemas, quotas, and billing behavior, always follow the live pages at [docs.videodb.io](https://docs.videodb.io/) and your VideoDB console.*
