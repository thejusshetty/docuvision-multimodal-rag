import os
import re
import math
import time
import pymupdf
import chromadb
from collections import Counter
from PIL import Image
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

chroma_client = chromadb.PersistentClient(path="./chroma_db")

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "are", "was", "were",
    "what", "when", "where", "which", "who", "how", "show", "tell", "describe",
    "explain", "about", "into", "pdf", "file", "document", "report", "shown",
    "give", "find", "can", "you", "please", "image", "diagram", "chart", "graph",
    "photo", "picture", "figure", "table", "page", "pages", "first", "second"
}

VISUAL_INTENT_WORDS = {
    "image", "diagram", "chart", "graph", "photo", "picture", "figure", "fig",
    "table", "layout", "architecture", "visual", "map", "illustration", "show", "look"
}


def get_collection():
    return chroma_client.get_or_create_collection(name="pdf_knowledge")


def safe_slug(filename):
    base = os.path.splitext(os.path.basename(filename))[0]
    return re.sub(r"[^a-zA-Z0-9_-]", "_", base).lower()


def get_database_stats():
    collection = get_collection()
    data = collection.get(include=["metadatas"])
    metadatas = data.get("metadatas") or []

    sources = sorted({m.get("source") for m in metadatas if m.get("source")})
    unique_pages = {m.get("page") for m in metadatas if m.get("page")}
    visual_pages = {m.get("page") for m in metadatas if m.get("has_visual")}

    return {
        "documents": sources,
        "active_file": sources[0] if sources else "",
        "text_chunks": len(unique_pages),
        "visual_pages": len(visual_pages),
        "total_items": len(metadatas)
    }


def render_page_png(pdf_path, source_name, page_num):
    """Render the exact requested PDF page at 150 DPI."""
    os.makedirs("extracted_images", exist_ok=True)
    img_path = f"extracted_images/{safe_slug(source_name)}_page_{page_num}_visual.png"
    if os.path.exists(img_path):
        return img_path

    if not pdf_path or not os.path.exists(pdf_path):
        candidate = os.path.join("uploaded_pdfs", source_name)
        if os.path.exists(candidate):
            pdf_path = candidate

    if pdf_path and os.path.exists(pdf_path):
        try:
            doc = pymupdf.open(pdf_path)
            if 1 <= page_num <= len(doc):
                pix = doc[page_num - 1].get_pixmap(dpi=150)
                pix.save(img_path)
                return img_path
        except Exception as e:
            print(f"Page render error for page {page_num}: {e}")

    return None


def rank_candidate_pages(collection, question, max_candidates=6):
    """Rank every PDF page using IDF-weighted BM25, exact page/figure hits, and visual-page boosting."""
    all_data = collection.get(include=["documents", "metadatas"])
    docs = all_data.get("documents") or []
    metas = all_data.get("metadatas") or []

    if not docs:
        return []

    # Group chunks by PDF page number
    pages = {}
    for doc, meta in zip(docs, metas):
        p = meta["page"]
        if p not in pages:
            pages[p] = {
                "page": p,
                "page_label": meta.get("page_label", str(p)),
                "source": meta.get("source", "Uploaded PDF"),
                "pdf_path": meta.get("pdf_path", ""),
                "has_visual": bool(meta.get("has_visual", False)),
                "visual_score": float(meta.get("visual_score", 0.0)),
                "texts": []
            }
        pages[p]["texts"].append(doc)

    # Build full page text and token frequencies for IDF calculation
    total_pages = len(pages)
    doc_freq = Counter()
    for p_info in pages.values():
        full_txt = "\n".join(p_info["texts"])
        p_info["full_text"] = full_txt
        p_info["lower_text"] = full_txt.lower()
        tokens = set(re.findall(r"[a-z0-9]+", p_info["lower_text"]))
        p_info["tokens"] = tokens
        for tok in tokens:
            doc_freq[tok] += 1

    q_lower = question.lower()
    raw_q_tokens = re.findall(r"[a-z0-9]+", q_lower)
    has_visual_intent = any(w in raw_q_tokens for w in VISUAL_INTENT_WORDS)

    # Detect explicit page numbers mentioned by user (e.g., "page 3", "p. 54")
    explicit_page_nums = {
        int(m) for m in re.findall(r"\b(?:page|pg\.?|p\.?)\s*(\d+)\b", q_lower)
    }

    # Detect explicit Figure / Table numbers (e.g., "Figure 1", "Table 2")
    explicit_figs = re.findall(r"\b(?:figure|fig\.?|table|chart|diagram)\s*(\d+)\b", q_lower)

    # Meaningful content words (keep technical terms, acronyms, numbers)
    q_terms = [t for t in raw_q_tokens if len(t) >= 2 and t not in STOPWORDS]
    q_bigrams = [f"{q_terms[i]} {q_terms[i + 1]}" for i in range(len(q_terms) - 1)]

    ranked = []
    for p, p_info in pages.items():
        score = 0.0
        lower_txt = p_info["lower_text"]

        # 1. Exact page number boost if user asked for a specific page
        if p in explicit_page_nums or str(p_info["page_label"]) in {str(n) for n in explicit_page_nums}:
            score += 500.0

        # 2. Exact Figure/Table number boost
        for num in explicit_figs:
            if re.search(rf"\b(?:figure|fig\.?|table|chart|diagram)\s*{num}\b", lower_txt):
                score += 80.0

        # 3. IDF-weighted keyword matching (rare terms in the PDF score highest)
        matched_terms = 0
        for term in q_terms:
            if term in p_info["tokens"]:
                df = doc_freq[term]
                idf = math.log((total_pages + 1.0) / (df + 0.5)) + 1.0
                freq = lower_txt.count(term)
                score += idf * (1.0 + math.log(1.0 + freq))
                matched_terms += 1

        # 4. Exact two-word phrase match bonus
        for bg in q_bigrams:
            if bg in lower_txt:
                score += 12.0

        # 5. Visual page boost when query asks for diagrams/images/charts/photos
        if has_visual_intent and p_info["has_visual"] and matched_terms > 0:
            score += 15.0 + min(p_info["visual_score"] * 0.25, 25.0)

        # Overview query fallback (Pages 1-2)
        if not q_terms and p in (1, 2):
            score += 10.0

        if score > 0:
            ranked.append((score, p_info))

    ranked.sort(key=lambda x: x[0], reverse=True)

    # If nothing matched lexically (very broad question), include opening pages + top visual pages
    if not ranked:
        fallback = sorted(
            pages.values(),
            key=lambda x: (1 if x["page"] <= 2 else 0, x["visual_score"]),
            reverse=True
        )[:max_candidates]
        return [(10.0, p_info) for p_info in fallback]

    return ranked[:max_candidates]


def ask_question(question, history=None, top_k=6, min_similarity=15.0):
    """Retrieve exact candidate pages, let Gemini Vision verify which pages answer the query, and display only those page visuals."""
    collection = get_collection()
    stats = get_database_stats()

    if stats["total_items"] == 0:
        return (
            "No PDF is currently loaded. Click **+ Add PDF** below to upload a document first.",
            []
        )

    candidates = rank_candidate_pages(collection, question, max_candidates=top_k)
    candidate_map = {}
    retrieved_texts = []
    retrieved_images = []

    for score, p_info in candidates:
        p = p_info["page"]
        sim_pct = min(99.0, round(55.0 + min(score, 44.0), 1))
        img_path = render_page_png(p_info["pdf_path"], p_info["source"], p)
        candidate_map[p] = {
            "page": p,
            "page_label": p_info["page_label"],
            "source": p_info["source"],
            "similarity": sim_pct,
            "has_visual": p_info["has_visual"],
            "snippet": p_info["full_text"][:240].strip(),
            "image_path": img_path
        }

        retrieved_texts.append(
            f"=== PDF PAGE {p} (Printed Page {p_info['page_label']}) ===\n{p_info['full_text'][:3200]}"
        )
        if img_path and os.path.exists(img_path):
            with Image.open(img_path) as img:
                # Attach label before each image so Gemini knows the exact page number of every image
                retrieved_images.append(f"[Attached Image for PDF Page {p}]:")
                retrieved_images.append(img.copy())

    history_block = ""
    if history:
        recent = history[-4:]
        lines = [f"{m['role'].capitalize()}: {m['content']}" for m in recent]
        history_block = "Previous Conversation:\n" + "\n".join(lines) + "\n\n"

    context_text = "\n\n".join(retrieved_texts)
    prompt = f"""
    You are a strict, high-precision Multi-Modal PDF Analyst.
    You are given extracted text AND the rendered page images for specific pages of the uploaded PDF.

    CRITICAL RULES:
    1. Answer ONLY using facts, numbers, diagrams, charts, and photos present inside the provided PDF pages. NEVER use outside knowledge or guess.
    2. If the user asks a twisted or multi-part question, combine and synthesize facts across the relevant provided PDF pages accurately.
    3. If the answer or requested diagram is NOT present anywhere in the provided PDF pages, say clearly: "That information is not present in the uploaded PDF."
    4. Always cite the exact **PDF Page** number inline (e.g., **PDF Page 54**), and if the printed footer number differs, note it in parentheses (e.g., **PDF Page 54 / Doc Page 50**).
    5. Use clean Gemini formatting: a direct summary first, followed by **bullet points**, **bold key facts**, or a **Markdown table** where helpful.
    6. MANDATORY FINAL LINE: On the very last line of your output, write ONLY:
       USED_PAGES: [comma-separated integers of the PDF pages you actually used to answer or that contain the requested diagram/chart, e.g. USED_PAGES: [54] or USED_PAGES: [12, 54], or USED_PAGES: [] if not found]

    {history_block}Provided PDF Pages:
    {context_text}

    User Question: {question}
    """

    contents = [prompt] + retrieved_images
    raw_answer = None

    for attempt in range(4):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=contents
            )
            raw_answer = response.text or ""
            break
        except Exception as e:
            if "429" in str(e):
                raise RuntimeError("Gemini generation rate limit reached briefly. Wait 15 seconds and try again.")
            print(f"Server busy ({attempt + 1}/4). Retrying in 3 seconds...")
            time.sleep(3)

    if raw_answer is None:
        raise RuntimeError("Gemini is temporarily overloaded. Please try again in a few seconds.")

    # Parse USED_PAGES tag so the UI displays ONLY the exact page images Gemini verified
    used_pages = []
    match = re.search(r"USED_PAGES:\s*\[([^\]]*)\]", raw_answer)
    if match:
        nums_str = match.group(1).strip()
        if nums_str:
            used_pages = [int(n.strip()) for n in nums_str.split(",") if n.strip().isdigit()]
        clean_answer = re.sub(r"\n?USED_PAGES:\s*\[[^\]]*\]\s*$", "", raw_answer).strip()
    else:
        clean_answer = raw_answer.strip()
        # Fallback: extract any PDF Page X cited in the answer
        used_pages = [int(n) for n in re.findall(r"PDF Page\s+(\d+)", clean_answer)]

    structured_sources = []
    seen_p = set()

    # Add visual cards ONLY for the verified used pages
    for p in used_pages:
        if p in candidate_map and p not in seen_p:
            seen_p.add(p)
            info = candidate_map[p]
            if info["image_path"]:
                structured_sources.append({
                    "page": p,
                    "page_label": info["page_label"],
                    "type": "image",
                    "source": info["source"],
                    "similarity": info["similarity"],
                    "snippet": f"PDF Page {p} visual",
                    "image_path": info["image_path"]
                })
            structured_sources.append({
                "page": p,
                "page_label": info["page_label"],
                "type": "text",
                "source": info["source"],
                "similarity": info["similarity"],
                "snippet": info["snippet"],
                "image_path": None
            })

    return clean_answer, structured_sources
