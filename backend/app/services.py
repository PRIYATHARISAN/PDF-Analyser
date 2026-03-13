"""PDF processing and question-answering logic."""

import os
import re
import shutil
import tempfile

from pypdf import PdfReader

from typing import Dict, List, Set, Tuple

from app.config import settings
from app.models import infer_text

# ---- In-memory document store ----
chunks: List[str] = []
page_map: List[int] = []


def _split_text(text: str) -> List[str]:
    pieces = []
    start = 0
    while start < len(text):
        end = start + settings.CHUNK_SIZE
        pieces.append(text[start:end])
        start += settings.CHUNK_SIZE - settings.CHUNK_OVERLAP
    return pieces


def _tokenize(text: str) -> Set[str]:
    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


def _score_chunk(question_tokens: Set[str], chunk: str) -> int:
    return len(question_tokens.intersection(_tokenize(chunk)))


def _build_prompt(question: str, context: str) -> str:
    return (
        "You are answering questions only from the provided PDF context. "
        "If the answer is not present in the context, say the document does not contain that information.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n\n"
        "Answer:"
    )


def process_pdf(file) -> dict:
    """Extract text from a PDF and build chunks for inference."""
    global chunks, page_map

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    try:
        shutil.copyfileobj(file, tmp)
        tmp.close()

        reader = PdfReader(tmp.name)
        page_texts: List[Tuple[int, str]] = []

        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                page_texts.append((i + 1, page_text))

        if not page_texts:
            return {"error": "No readable text found in PDF."}

        # Build chunks with page tracking
        chunks = []
        page_map = []
        for page_num, pt in page_texts:
            page_chunks = _split_text(pt)
            chunks.extend(page_chunks)
            page_map.extend([page_num] * len(page_chunks))

        return {
            "pages": len(reader.pages),
            "chunks": len(chunks),
        }
    finally:
        os.unlink(tmp.name)


def answer_question(question: str) -> dict:
    """Retrieve relevant chunks and generate an answer with Hugging Face API."""
    if not chunks:
        return {"error": "Please upload and process a PDF first."}

    question_tokens = _tokenize(question)
    ranked_chunks = sorted(
        ((idx, _score_chunk(question_tokens, chunk)) for idx, chunk in enumerate(chunks)),
        key=lambda item: item[1],
        reverse=True,
    )
    top_matches = ranked_chunks[: settings.TOP_K]

    if not top_matches or top_matches[0][1] == 0:
        top_matches = [(idx, 0) for idx in range(min(settings.TOP_K, len(chunks)))]

    sources: List[Dict[str, object]] = []
    context = ""
    for i, score in top_matches:
        context += chunks[i] + "\n"
        sources.append({
            "chunk": chunks[i][:200] + ("..." if len(chunks[i]) > 200 else ""),
            "page": page_map[i],
            "relevance": round(score / max(len(question_tokens), 1), 3),
        })

    answer = infer_text(_build_prompt(question, context))

    return {"answer": answer.strip(), "sources": sources}
