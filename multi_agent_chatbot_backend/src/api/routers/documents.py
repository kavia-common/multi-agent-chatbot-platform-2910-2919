from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..schemas.documents import DocumentUploadResponse, DocumentQueryRequest, DocumentQueryResponse
from ..utils.deps import get_db_dep, get_current_user
from ..services.rag import simple_chunk_text, naive_search_chunks

router = APIRouter()


def _insert_document(db: Session, user_id: Optional[str], title: str, source: str, uri: Optional[str], tags: Optional[List[str]]):
    stmt = text("""
        INSERT INTO documents (user_id, title, source, uri, tags, metadata)
        VALUES (:uid, :title, :source, :uri, :tags, '{}'::jsonb)
        RETURNING id
    """)
    row = db.execute(stmt, {"uid": user_id, "title": title, "source": source, "uri": uri, "tags": tags}).first()
    return str(row[0])


def _insert_chunk(db: Session, document_id: str, idx: int, text_content: str):
    stmt = text("""
        INSERT INTO document_chunks (document_id, chunk_index, text, embedding, metadata)
        VALUES (:did, :cidx, :text, NULL, '{}'::jsonb)
    """)
    db.execute(stmt, {"did": document_id, "cidx": idx, "text": text_content})


# PUBLIC_INTERFACE
@router.post("/upload", summary="Upload a document", response_model=DocumentUploadResponse)
async def upload_document(
    title: str = Form(...),
    file: UploadFile = File(...),
    source: str = Form("upload"),
    uri: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),  # comma-separated
    db: Session = Depends(get_db_dep),
    user=Depends(get_current_user),
) -> DocumentUploadResponse:
    """
    Upload a document and chunk it for retrieval.

    Parameters:
        title: Title of the document.
        file: File upload (text-based).
        source: Source label.
        uri: Optional canonical URI/path.
        tags: Optional comma separated tags.
        db: SQLAlchemy session.
        user: Authenticated user.

    Returns:
        DocumentUploadResponse with document_id and chunk_count.
    """
    content_bytes = await file.read()
    try:
        text_content = content_bytes.decode("utf-8", errors="ignore")
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not decode file as text")

    doc_id = _insert_document(db, user["id"], title, source, uri, tags.split(",") if tags else None)

    chunks = simple_chunk_text(text_content)
    for idx, chunk in enumerate(chunks):
        _insert_chunk(db, doc_id, idx, chunk)
    db.commit()

    return DocumentUploadResponse(document_id=doc_id, chunk_count=len(chunks))


# PUBLIC_INTERFACE
@router.post("/query", summary="Query documents (naive search)", response_model=DocumentQueryResponse)
def query_documents(payload: DocumentQueryRequest, db: Session = Depends(get_db_dep), user=Depends(get_current_user)) -> DocumentQueryResponse:
    """
    Performs a naive keyword-based search over document_chunks for the user's documents.

    Parameters:
        payload: DocumentQueryRequest with query string and top_k.
        db: SQLAlchemy session.
        user: Current authenticated user.

    Returns:
        DocumentQueryResponse with retrieved documents/chunks.
    """
    hits = naive_search_chunks(db, user_id=user["id"], query=payload.query, top_k=payload.top_k)
    return DocumentQueryResponse(results=hits)
