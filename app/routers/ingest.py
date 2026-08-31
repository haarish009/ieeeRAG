from uuid import UUID

from fastapi import APIRouter, HTTPException, Request

from app.ingest import ingest_pdf
from app.schemas import DocumentOut, IngestRequest, IngestResponse

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
async def ingest(request: Request, body: IngestRequest) -> IngestResponse:
    pool = request.app.state.pool
    embedder = request.app.state.embedder
    try:
        document_id, filename, chunk_count = await ingest_pdf(
            pool, embedder, body.path, title=body.title, source=body.source
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return IngestResponse(document_id=document_id, filename=filename, chunk_count=chunk_count)


@router.get("/documents", response_model=list[DocumentOut])
async def list_documents(request: Request) -> list[DocumentOut]:
    pool = request.app.state.pool
    rows = await pool.fetch(
        """
        SELECT
            d.id,
            d.filename,
            d.title,
            d.source,
            d.created_at,
            COUNT(c.id) AS chunk_count
        FROM documents d
        LEFT JOIN chunks c ON c.document_id = d.id
        GROUP BY d.id
        ORDER BY d.created_at DESC
        """
    )
    return [DocumentOut(**row) for row in rows]


@router.delete("/documents/{document_id}", status_code=204)
async def delete_document(request: Request, document_id: UUID) -> None:
    pool = request.app.state.pool
    result = await pool.execute("DELETE FROM documents WHERE id = $1", document_id)
    if result == "DELETE 0":
        raise HTTPException(status_code=404, detail="Document not found")
