import os
import re
import glob
import math
import zlib
import pymupdf
import chromadb

chroma_client = chromadb.PersistentClient(path="./chroma_db")

os.makedirs("extracted_images", exist_ok=True)
os.makedirs("uploaded_pdfs", exist_ok=True)

INGEST_STATE = {
    "indexing": False,
    "progress_msg": "",
    "active_file": "",
    "pdf_path": ""
}

CAPTION_RE = re.compile(r"\b(?:figure|fig\.?|table|chart|diagram|exhibit|map)\s*\d*\b", re.IGNORECASE)


def get_collection():
    return chroma_client.get_or_create_collection(name="pdf_knowledge")


def reset_knowledge_base():
    """Wipe previous PDF vectors and extracted images so only the active PDF is remembered."""
    try:
        chroma_client.delete_collection(name="pdf_knowledge")
    except Exception:
        pass
    chroma_client.get_or_create_collection(name="pdf_knowledge")

    for img_file in glob.glob("extracted_images/*"):
        try:
            os.remove(img_file)
        except Exception:
            pass

    INGEST_STATE["active_file"] = ""
    INGEST_STATE["progress_msg"] = ""
    INGEST_STATE["pdf_path"] = ""


def safe_slug(filename):
    base = os.path.splitext(os.path.basename(filename))[0]
    return re.sub(r"[^a-zA-Z0-9_-]", "_", base).lower()


def chunk_text(text, chunk_size=1400, overlap=250):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start += chunk_size - overlap
    return chunks


def local_embed(text, dim=384):
    """Fast local 384-d unit vector."""
    vec = [0.0] * dim
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if not tokens:
        vec[0] = 1.0
        return vec

    for tok in tokens:
        h = zlib.crc32(tok.encode("utf-8"))
        vec[h % dim] += 1.0 if (h & 0x80000000) == 0 else -1.0

    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def analyze_page_visuals(page, text):
    """Detect whether a page contains real photographs, diagrams, charts, or tables."""
    # Filter out tiny 1x1 or icon-sized images
    real_images = 0
    for img_info in page.get_images(full=True):
        width = img_info[2] if len(img_info) > 2 else 0
        height = img_info[3] if len(img_info) > 3 else 0
        if width >= 100 and height >= 100:
            real_images += 1

    drawings = len(page.get_drawings())
    has_caption = bool(CAPTION_RE.search(text))
    is_low_text_visual = len(text) < 350 and (real_images > 0 or drawings > 12)

    has_visual = (real_images > 0) or (drawings > 35) or is_low_text_visual or (has_caption and drawings > 12)
    visual_score = (real_images * 30.0) + min(drawings, 120) * 0.35 + (20.0 if has_caption else 0.0)
    return has_visual, round(visual_score, 1)


def process_pdf(pdf_path, source_name=None):
    """Index all text chunks and visual metadata locally in ~1-2 seconds."""
    if source_name is None:
        source_name = os.path.basename(pdf_path)

    reset_knowledge_base()
    collection = get_collection()

    id_prefix = f"{safe_slug(source_name)}_"
    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)

    INGEST_STATE["indexing"] = True
    INGEST_STATE["active_file"] = source_name
    INGEST_STATE["pdf_path"] = pdf_path
    INGEST_STATE["progress_msg"] = f"Indexing {source_name} (0/{total_pages})..."
    print(f"Processing {source_name} ({total_pages} pages)...")

    all_ids = []
    all_embeddings = []
    all_documents = []
    all_metadatas = []
    visual_count = 0

    try:
        for page_num in range(total_pages):
            page = doc[page_num]
            pdf_page_no = page_num + 1
            printed_label = (page.get_label() or str(pdf_page_no)).strip()
            INGEST_STATE["progress_msg"] = f"Indexing page {pdf_page_no}/{total_pages}..."

            text = page.get_text("text").strip()
            has_visual, visual_score = analyze_page_visuals(page, text)
            if has_visual:
                visual_count += 1

            page_text = text if text else f"[Visual / Image-only Page {pdf_page_no}]"
            chunks = chunk_text(page_text, chunk_size=1400, overlap=250)

            for idx, chunk in enumerate(chunks):
                all_ids.append(f"{id_prefix}page_{pdf_page_no}_text_{idx}")
                all_embeddings.append(local_embed(chunk))
                all_documents.append(chunk)
                all_metadatas.append({
                    "type": "text",
                    "page": pdf_page_no,
                    "page_label": printed_label,
                    "source": source_name,
                    "pdf_path": pdf_path,
                    "has_visual": has_visual,
                    "visual_score": visual_score
                })

        for start in range(0, len(all_ids), 100):
            end = start + 100
            collection.upsert(
                ids=all_ids[start:end],
                embeddings=all_embeddings[start:end],
                documents=all_documents[start:end],
                metadatas=all_metadatas[start:end]
            )

        print(f"Done! {source_name} indexed ({total_pages} pages, {visual_count} visual pages detected).")
    finally:
        INGEST_STATE["indexing"] = False
        INGEST_STATE["progress_msg"] = ""
