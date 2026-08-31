from fastapi import APIRouter, HTTPException, Request

from app.generation import GenerationError, generate_answer
from app.retrieval import search
from app.schemas import AskRequest, AskResponse

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
async def ask(request: Request, body: AskRequest) -> AskResponse:
    pool = request.app.state.pool
    embedder = request.app.state.embedder
    sources = await search(pool, embedder, body.question, body.top_k)

    if not sources:
        raise HTTPException(status_code=404, detail="No ingested documents to search")

    try:
        answer = await generate_answer(body.question, sources)
    except GenerationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return AskResponse(question=body.question, answer=answer, sources=sources)
