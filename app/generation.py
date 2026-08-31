import httpx

from app.config import get_settings
from app.schemas import ChunkResult

PROMPT_TEMPLATE = """Answer the question using ONLY the numbered context below. \
Cite sources inline like [1], [2]. If the answer isn't in the context, say you don't know.

{context}

Question: {question}
Answer:"""


class GenerationError(RuntimeError):
    pass


def _format_pages(source: ChunkResult) -> str:
    if source.page_start is None:
        return "page unknown"
    if source.page_start == source.page_end:
        return f"p. {source.page_start}"
    return f"p. {source.page_start}-{source.page_end}"


def build_prompt(question: str, sources: list[ChunkResult]) -> str:
    context = "\n\n".join(
        f"[{i}] ({_format_pages(source)}) {source.content}" for i, source in enumerate(sources, start=1)
    )
    return PROMPT_TEMPLATE.format(context=context, question=question)


async def generate_answer(question: str, sources: list[ChunkResult]) -> str:
    settings = get_settings()
    prompt = build_prompt(question, sources)

    try:
        async with httpx.AsyncClient(timeout=settings.ollama_timeout_seconds) as client:
            response = await client.post(
                f"{settings.ollama_base_url}/api/generate",
                json={"model": settings.ollama_model, "prompt": prompt, "stream": False},
            )
            response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        raise GenerationError(
            f"Ollama returned an error (is '{settings.ollama_model}' pulled? try: "
            f"docker compose exec ollama ollama pull {settings.ollama_model}): {exc}"
        ) from exc
    except httpx.HTTPError as exc:
        raise GenerationError(f"Could not reach Ollama at {settings.ollama_base_url}: {exc}") from exc

    answer = response.json().get("response", "").strip()
    if not answer:
        raise GenerationError("Ollama returned an empty response")
    return answer
