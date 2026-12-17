<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:06070c,45:131b33,100:7aa2ff&height=210&section=header&text=DocuVision&fontSize=74&fontColor=e8ebf7&fontAlignY=38&desc=Multi-Modal%20PDF%20RAG%20%E2%80%A2%20On-Demand%20Visual%20Verification%20%E2%80%A2%20Liquid-Glass%20UI&descAlignY=62&descSize=16&animation=fadeIn" width="100%" alt="DocuVision Header Banner" />

<a href="https://git.io/typing-svg">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=16&duration=2800&pause=900&color=7AA2FF&center=true&vCenter=true&width=760&lines=Upload+any+PDF.+Query+text%2C+charts%2C+tables+%26+diagrams.;Zero-quota+local+IDF+%2B+visual-page+hybrid+retrieval.;On-demand+PyMuPDF+rendering+%2B+Gemini+Vision+grounding.;7+procedural+ASCII+canvas+species+behind+liquid+glass." alt="Typing SVG" />
</a>

<br/>

<p>
  <a href="https://docuvision-multimodal-rag.onrender.com">
    <img src="https://img.shields.io/badge/LIVE_DEMO-OPEN_APP-7aa2ff?style=for-the-badge&logo=render&logoColor=06070c" alt="Live Demo" />
  </a>
  <a href="https://github.com/thejusshetty/docuvision-multimodal-rag/stargazers">
    <img src="https://img.shields.io/github/stars/thejusshetty/docuvision-multimodal-rag?style=for-the-badge&color=e8a27c&logo=github" alt="Stars" />
  </a>
  <a href="https://github.com/thejusshetty/docuvision-multimodal-rag/network/members">
    <img src="https://img.shields.io/github/forks/thejusshetty/docuvision-multimodal-rag?style=for-the-badge&color=6db08a&logo=git" alt="Forks" />
  </a>
  <a href="https://github.com/thejusshetty/docuvision-multimodal-rag/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/LICENSE-MIT-e8ebf7?style=for-the-badge" alt="MIT License" />
  </a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/ChromaDB-Vector_Store-ff6f61?style=flat-square" />
  <img src="https://img.shields.io/badge/PyMuPDF-Renderer-4f8bf9?style=flat-square" />
  <img src="https://img.shields.io/badge/Gemini_3.5_Flash--Lite-Multimodal_Vision-8e75b2?style=flat-square&logo=googlegemini&logoColor=white" />
  <img src="https://img.shields.io/badge/Vanilla_JS-60_FPS_Canvas-f7df1e?style=flat-square&logo=javascript&logoColor=black" />
</p>

<p>
  <a href="#-live-preview">Live Preview</a> •
  <a href="#-why-docuvision-stands-out">Highlights</a> •
  <a href="#-system-architecture">Architecture</a> •
  <a href="#-glyph-animals-ui-engine">UI Engine</a> •
  <a href="#-api-reference">API</a> •
  <a href="#-run-locally">Quick Start</a> •
  <a href="#-cloud-deployment">Deploy</a>
</p>

</div>

---

## Live Preview

> **Tip:** Add a 15–30 second recording at `assets/demo.gif` and two screenshots inside `assets/` (instructions in the deployment guide) to showcase real chart citations and the liquid-glass canvas.

<div align="center">
  <img src="assets/demo.gif" width="94%" alt="DocuVision Live Demo — Upload PDF, ask chart question, click to zoom matched page" />
</div>

<br/>

| Liquid-Glass Workspace & Visual Citations | Full-Resolution Lightbox & Live Tweaks |
| :---: | :---: |
| <img src="assets/preview-answer.png" width="100%" alt="Matched PDF page thumbnails above a cited Markdown response" /> | <img src="assets/preview-tweaks.png" width="100%" alt="Procedural ASCII canvas Tweaks panel and liquid-glass sliders" /> |

---

## Why DocuVision Stands Out

Most PDF chatbots break down on **charts, dense tables, diagram pages, and embedding API rate limits**. DocuVision solves those pain points with a framework-free engineering pipeline:

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Single-PDF Ephemeral Memory</h3>
      <p>Uploading a new PDF wipes the active ChromaDB collection and clears extracted PNGs immediately, keeping answers isolated to the document currently open—with a one-click <b>Forget</b> control.</p>
    </td>
    <td width="50%" valign="top">
      <h3>Zero-Quota Local Retrieval</h3>
      <p>Replaces external embedding API calls with instant 384-d local hashing vectors, IDF-weighted keyword matching, explicit page/figure detection, and visual-page scoring—avoiding embedding <code>429</code> limits.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Exact Page & Visual Sync</h3>
      <p>Renders candidate PDF pages on demand at 150 DPI via PyMuPDF, labels each attached image for Gemini Vision, and parses a structured <code>USED_PAGES</code> tag so the UI displays <b>only</b> the pages actually used.</p>
    </td>
    <td width="50%" valign="top">
      <h3>Dual Page Numbering</h3>
      <p>Tracks both the PDF viewer index (e.g., <code>PDF Page 54</code>) and embedded footer labels (e.g., <code>Doc Page 50</code>), so citations match what readers see in real reports with front-matter covers.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Voice-to-Text Input</h3>
      <p>Built-in microphone transcription uses the browser Web Speech API with automatic fallback to Gemini audio transcription (<code>POST /api/transcribe</code>) when browser speech recognition is unavailable.</p>
    </td>
    <td width="50%" valign="top">
      <h3>Liquid-Glass Procedural UI</h3>
      <p>Single-file HTML/CSS/JS frontend featuring Chromium SVG displacement glass refraction, 7 interactive 60 FPS ASCII canvas ecosystems, live physics/glass sliders, Markdown tables, and click-to-zoom lightbox viewing.</p>
    </td>
  </tr>
</table>

---

## System Architecture

### Ingestion & Retrieval Pipeline

```mermaid
flowchart TB
    subgraph Client["Frontend — index.html (Vanilla HTML/CSS/JS)"]
        UI["Liquid-Glass Composer + Chat Thread"]
        MIC["Mic Input (Web Speech / Audio Blob)"]
        CANVAS["60 FPS ASCII Canvas (7 Species)"]
        ZOOM["Visual Gallery + Lightbox Zoom"]
    end

    subgraph API["Backend — server.py (FastAPI + Uvicorn)"]
        UP["POST /api/upload (BackgroundTasks)"]
        ASK["POST /api/ask"]
        TR["POST /api/transcribe"]
        ST["GET /api/stats & POST /api/reset"]
    end

    subgraph Ingest["Indexing Engine — ingest.py"]
        WIPE["reset_knowledge_base()"]
        PARSE["PyMuPDF Text + Visual Analyzer"]
        CHUNK["Overlapping Chunks (1400 / 250) + CRC32 384-d Vector"]
        DB[("ChromaDB Persistent Store")]
    end

    subgraph Query["Multimodal Engine — query.py"]
        RANK["IDF Keyword + Page/Figure + Visual Booster"]
        RENDER["On-Demand PyMuPDF PNG Render (150 DPI)"]
        GEM["Gemini 3.5 Flash-Lite (Text + Labeled Images)"]
        SYNC["USED_PAGES Parser & Source Synchronizer"]
    end

    UI -->|"Upload PDF"| UP --> WIPE --> PARSE --> CHUNK --> DB
    MIC -->|"Fallback audio"| TR --> GEM
    UI -->|"Question + history"| ASK --> RANK
    DB --> RANK --> RENDER --> GEM --> SYNC --> ZOOM
    SYNC -->|"Formatted Markdown + Matched PNGs"| UI
    UI <-->|"Live indexing progress"| ST
```

### Query-to-Citation Sequence

```mermaid
sequenceDiagram
    actor User
    participant UI as index.html
    participant Server as server.py (FastAPI)
    participant RAG as query.py (ChromaDB + PyMuPDF)
    participant Gemini as gemini-3.5-flash-lite

    User->>UI: Ask question (typed or spoken)
    UI->>Server: POST /api/ask {question, history}
    Server->>RAG: rank_candidate_pages(top_k=6)
    RAG->>RAG: Score pages (Page/Fig Boost + IDF + Bigrams + Visual Score)
    RAG->>RAG: Render candidate PNGs at 150 DPI
    RAG->>Gemini: Text excerpts + labeled page images + strict grounding prompt
    Gemini-->>RAG: Structured Markdown answer + USED_PAGES: [...]
    RAG-->>Server: Clean answer + verified visual/text source cards
    Server-->>UI: JSON response
    UI-->>User: Render matched page thumbnails on top + cited answer below
```

---

## Glyph Animals UI Engine

Every background animation is drawn procedurally cell-by-cell on a 2D `<canvas>` using `Geist Mono` glyphs—with no sprites, videos, or external image files. Click anywhere on the grid to **scatter** the flock (or **drop food** for Sea turtles), and open **Tweaks** (top-right) to tune physics, ASCII density, hue shift, and SVG liquid-glass refraction live.

| Species | Swatch | Default Course | Motion & Interactive Behavior |
| :--- | :---: | :---: | :--- |
| **Moth** | ![#e8a27c](https://img.shields.io/badge/%E2%97%8F-e8a27c?style=flat-square) | `49°` (NE) | Wing flutter/glide bursts, trail dust shedding, tap startles away |
| **Rabbit** | ![#f8c7b5](https://img.shields.io/badge/%E2%97%8F-f8c7b5?style=flat-square) | `0°` (East) | Side-view hop cycles with footprints, ears flatten when fleeing |
| **Sea turtle** | ![#6db08a](https://img.shields.io/badge/%E2%97%8F-6db08a?style=flat-square) | `49°` (NE) | Lazy S-curve swimming; **click drops drifting food pellets** they chase |
| **Squid** | ![#e86aa0](https://img.shields.io/badge/%E2%97%8F-e86aa0?style=flat-square) | `131°` (NW) | Mantle pulse jetting, glowing rim, trailing tentacles & marine snow |
| **Owl** | ![#d9c3a0](https://img.shields.io/badge/%E2%97%8F-d9c3a0?style=flat-square) | `49°` (NE) | Hover → swoop → cruise state machine with wing-tuck dive trails |
| **Flying fish** | ![#85e3dd](https://img.shields.io/badge/%E2%97%8F-85e3dd?style=flat-square) | `131°` (NW) | Underwater wait → arc leap with spread pectoral fins & splash ripples |
| **Eagle** | ![#e6e9f2](https://img.shields.io/badge/%E2%97%8F-e6e9f2?style=flat-square) | `49°` (NE) | Slow soaring wingbeats, optional folding flap toggle, slotted tips |

---

## Interactive Deep-Dive

<details>
<summary><b>How Hybrid Page Ranking & Visual Detection Work</b></summary>

<br/>

During upload, `ingest.py` evaluates every page without making slow API calls:
- **Real Image Filter:** Counts embedded images where `width >= 100` and `height >= 100` (ignoring tiny icons/logos).
- **Visual Score Formula:** `real_images * 30.0 + min(drawings, 120) * 0.35 + (20.0 if caption_found else 0.0)`
- **Chunking:** Overlapping windows of `1400` characters (`250` char overlap), embedded locally into 384-d unit vectors via CRC32 hashing and batch-upserted into ChromaDB in groups of `100`.

At query time, `query.py` ranks pages using:
- **Explicit Page Mention:** `+500.0` (checks both PDF viewer index and printed footer label).
- **Explicit Figure/Table Reference:** `+80.0` for hits like `Figure 1`, `Table 2`, `Chart 3`, `Diagram 4`.
- **IDF-Weighted Term Scoring:** `idf = ln((N + 1) / (df + 0.5)) + 1.0`, scaled by `1 + ln(1 + freq)`.
- **Exact Two-Word Phrase Bonus:** `+12.0` per matching bigram.
- **Visual Intent Boost:** `+15.0 + min(visual_score * 0.25, 25.0)` when the prompt references images, diagrams, charts, graphs, maps, photos, or layout.
- **Strict Grounding:** Top 6 pages are rendered at 150 DPI and sent to `gemini-3.5-flash-lite` with an explicit instruction to answer strictly from the attached pages and emit `USED_PAGES: [...]`.

</details>

<details>
<summary><b>REST API Reference</b></summary>

<br/>

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the single-file `index.html` web interface |
| `GET` | `/api/stats` | Returns active filename, page count, visual page count, and live indexing progress |
| `POST` | `/api/reset` | Deletes the active ChromaDB collection and wipes `extracted_images/` |
| `POST` | `/api/upload` | Resets old PDF memory, saves new file, and runs `process_pdf` in a background task |
| `POST` | `/api/ask` | Accepts `{question, min_similarity, history}` and returns cited Markdown + verified page images |
| `POST` | `/api/transcribe` | Transcribes uploaded audio (`audio/webm`) using Gemini as a voice-input fallback |

Example query request:

```bash
curl -X POST [http://127.0.0.1:8000/api/ask](http://127.0.0.1:8000/api/ask) \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Explain the key metrics shown in Figure 1",
    "min_similarity": 15.0,
    "history": []
  }'
```

</details>

<details>
<summary><b>Project Directory Structure</b></summary>

<br/>

```text
docuvision-multimodal-rag/
├── assets/                  # Demo GIF & screenshots used in this README
│   ├── demo.gif
│   ├── preview-answer.png
│   └── preview-tweaks.png
├── server.py                # FastAPI routes, static image mount & background uploads
├── ingest.py                # Ephemeral DB reset, PyMuPDF parser & local hashing embeddings
├── query.py                 # Hybrid IDF/visual ranker, on-demand PNG render & Gemini Vision
├── index.html               # Liquid-glass UI, 7 ASCII species canvas & voice input
├── requirements.txt         # Production Python dependencies
├── .gitignore               # Protects .env, venv/, local DBs & uploaded PDFs
├── LICENSE                  # MIT License
└── README.md                # You are here
```

</details>

<details>
<summary><b>Troubleshooting & Known Notes</b></summary>

<br/>

- **Render Free-Tier Cold Starts:** Hosted free instances generally sleep when idle, so the first visit after inactivity can take ~30–60 seconds to wake up.
- **Single Active Document:** Because uploading a new PDF resets memory for clean isolation, concurrent visitors testing at the exact same moment can overwrite each other's active document.
- **Chromium Liquid-Glass Filter:** The SVG `backdrop-filter: url(#liquid-glass)` refraction runs in Chromium browsers; other browsers gracefully render standard frosted glass.
- **Voice Input Permissions:** Microphone access works reliably on `http://127.0.0.1:8000` locally and over HTTPS in production deployments.

</details>

---

## Run Locally

**1. Clone the repository & create a virtual environment**

```bash
git clone [https://github.com/thejusshetty/docuvision-multimodal-rag.git](https://github.com/thejusshetty/docuvision-multimodal-rag.git)
cd docuvision-multimodal-rag
python -m venv venv
```

Activate the environment:
- **Windows (PowerShell):** `venv\Scripts\activate`
- **macOS / Linux:** `source venv/bin/activate`

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Configure your API key**

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

**4. Start the server**

```bash
python server.py
```

Open **`http://127.0.0.1:8000`** in Chrome, click **+ Add PDF**, and start asking questions about text, tables, charts, or diagrams.

---

## Cloud Deployment

This app deploys cleanly on **Render** as a Python Web Service:
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn server:app --host 0.0.0.0 --port $PORT`
- **Environment Variable:** `GEMINI_API_KEY` (your key from Google AI Studio)
- **Optional Environment Variable:** `PYTHON_VERSION` = `3.11.9`

---

## Roadmap

- [ ] Per-session document isolation using unique session IDs so multiple users can query different PDFs simultaneously
- [ ] Optional vector re-ranking with lightweight local sentence-transformers when deployed on higher-RAM instances
- [ ] Bounding-box highlighting around detected figures and tables inside the zoomed lightbox
- [ ] Export cited Q&A threads directly to Markdown or PDF reports

---

## Tech Stack

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Uvicorn](https://img.shields.io/badge/Uvicorn-499848?style=for-the-badge)
![PyMuPDF](https://img.shields.io/badge/PyMuPDF-4F8BF9?style=for-the-badge)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6F61?style=for-the-badge)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

</div>

---

<div align="center">

### Built by **Thejus Shetty**

<a href="https://github.com/thejusshetty">
  <img src="https://img.shields.io/badge/GitHub-thejusshetty-181717?style=for-the-badge&logo=github" alt="GitHub" />
</a>
<a href="https://www.linkedin.com/in/thejusshetty/">
  <img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin" alt="LinkedIn" />
</a>

<br/><br/>

*If you found DocuVision useful, consider dropping a star on the repository.*

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:7aa2ff,55:131b33,100:06070c&height=120&section=footer" width="100%" alt="Footer Wave" />

</div>
