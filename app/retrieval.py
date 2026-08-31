import asyncio

import asyncpg

from app.embeddings import EmbeddingModel
from app.schemas import ChunkResult


async def search(pool: asyncpg.Pool, embedder: EmbeddingModel, question: str, top_k: int) -> list[ChunkResult]:
    query_vector = await asyncio.to_thread(embedder.embed_query, question)

    rows = await pool.fetch(
        """
        SELECT
            c.id AS chunk_id,
            c.document_id,
            d.filename,
            c.content,
            c.page_start,
            c.page_end,
            1 - (c.embedding <=> $1) AS score
        FROM chunks c
        JOIN documents d ON d.id = c.document_id
        ORDER BY c.embedding <=> $1
        LIMIT $2
        """,
        query_vector,
        top_k,
    )

    return [ChunkResult(**row) for row in rows]
