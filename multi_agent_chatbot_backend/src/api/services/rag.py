from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import text

from ..schemas.documents import RetrievedDocument


# PUBLIC_INTERFACE
def simple_chunk_text(text_content: str, max_chars: int = 800) -> List[str]:
    """
    Splits text into simple fixed-size chunks at sentence boundaries if possible.
    """
    text_content = text_content.replace("\r\n", "\n")
    sentences = [s.strip() for s in text_content.split(". ") if s.strip()]
    chunks: List[str] = []
    current = ""
    for s in sentences:
        s2 = (s if s.endswith(".") else s + ".")
        if len(current) + len(s2) + 1 <= max_chars:
            current = (current + " " + s2).strip() if current else s2
        else:
            if current:
                chunks.append(current)
            current = s2
    if current:
        chunks.append(current)

    # If original had no punctuation, fallback slicing
    if not chunks:
        for i in range(0, len(text_content), max_chars):
            chunks.append(text_content[i:i + max_chars])
    return chunks


# PUBLIC_INTERFACE
def naive_search_chunks(db: Session, user_id: str, query: str, top_k: int = 5) -> List[RetrievedDocument]:
    """
    Naive keyword search across user's documents using ILIKE.
    """
    stmt = text("""
        SELECT dc.document_id, dc.chunk_index, dc.text, d.title,
               CASE WHEN dc.text ILIKE :q THEN 1.0 ELSE 0.0 END AS score
        FROM document_chunks dc
        JOIN documents d ON d.id = dc.document_id
        LEFT JOIN users u ON u.id = d.user_id
        WHERE (d.user_id = :uid OR d.user_id IS NULL)
          AND (dc.text ILIKE :q OR d.title ILIKE :q)
        ORDER BY score DESC, dc.chunk_index ASC
        LIMIT :k
    """)
    rows = db.execute(stmt, {"uid": user_id, "q": f"%{query}%", "k": top_k}).mappings().all()
    return [RetrievedDocument(
        document_id=str(r["document_id"]),
        chunk_index=int(r["chunk_index"]),
        text=r["text"],
        title=r["title"],
        score=float(r["score"]),
    ) for r in rows]
