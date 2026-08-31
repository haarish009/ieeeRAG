import asyncio
from pathlib import Path
from uuid import UUID

import asyncpg

from app.chunking import chunk_pages
from app.config import get_settings
from app.embeddings import EmbeddingModel
from app.pdf_extract import extract_pages

EMBED_BATCH_SIZE = 64


async def ingest_pdf(
    pool: asyncpg.Pool,
    embedder: EmbeddingModel,
    path: str,
    title: str | None = None,
    source: str | None = None,
) -> tuple[UUID, str, int]:
    settings = get_settings()
    pdf_path = Path(path)
    if not pdf_path.is_file():
        raise FileNotFoundError(f"No such PDF: {path}")

    pages = await asyncio.to_thread(extract_pages, pdf_path)
    chunks = chunk_pages(pages, chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)
    if not chunks:
        raise ValueError(f"No extractable text found in {path}")

    async with pool.acquire() as conn:
        async with conn.transaction():
            document_id = await conn.fetchval(
                """
                INSERT INTO documents (filename, title, source)
                VALUES ($1, $2, $3)
                RETURNING id
                """,
                pdf_path.name,
                title,
                source,
            )

            for batch_start in range(0, len(chunks), EMBED_BATCH_SIZE):
                batch = chunks[batch_start : batch_start + EMBED_BATCH_SIZE]
                vectors = await asyncio.to_thread(embedder.embed_documents, [c.content for c in batch])
                rows = [
                    (document_id, c.index, c.page_start, c.page_end, c.content, vector)
                    for c, vector in zip(batch, vectors)
                ]
                await conn.executemany(
                    """
                    INSERT INTO chunks (document_id, chunk_index, page_start, page_end, content, embedding)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    """,
                    rows,
                )

    return document_id, pdf_path.name, len(chunks)
