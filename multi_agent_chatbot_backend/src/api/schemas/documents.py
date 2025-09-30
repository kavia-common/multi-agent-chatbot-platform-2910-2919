from typing import List, Optional
from pydantic import BaseModel, Field


# PUBLIC_INTERFACE
class DocumentUploadResponse(BaseModel):
    """Response for upload containing document id and chunk count."""
    document_id: str
    chunk_count: int


# PUBLIC_INTERFACE
class RetrievedDocument(BaseModel):
    """Retrieved chunk information."""
    document_id: str
    chunk_index: int
    text: str
    title: Optional[str] = None
    score: float = Field(..., description="Naive similarity score")


# PUBLIC_INTERFACE
class DocumentQueryRequest(BaseModel):
    """Query request for document retrieval."""
    query: str
    top_k: int = 5


# PUBLIC_INTERFACE
class DocumentQueryResponse(BaseModel):
    """Query results."""
    results: List[RetrievedDocument]
