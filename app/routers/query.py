from fastapi import APIRouter, Request

from app.retrieval import search
from app.schemas import QueryRequest, QueryResponse

router = APIRouter()


@router.get("/health")
async def health(request: Request) -> dict:
    pool = request.app.state.pool
    async with pool.acquire() as conn:
        await conn.execute("SELECT 1")
    return {"status": "ok"}


@router.post("/query", response_model=QueryResponse)
async def query(request: Request, body: QueryRequest) -> QueryResponse:
    pool = request.app.state.pool
    embedder = request.app.state.embedder
    results = await search(pool, embedder, body.question, body.top_k)
    return QueryResponse(question=body.question, results=results)
