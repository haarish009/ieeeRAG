"""CLI ingestion, for large PDFs where an HTTP request would be a bad fit.

Run from the repo root: python -m scripts.ingest_cli data/pdfs/802.11-2020.pdf
"""

import argparse
import asyncio

from app.db import create_pool
from app.embeddings import EmbeddingModel
from app.ingest import ingest_pdf


async def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest a PDF into the RAG store")
    parser.add_argument("path", help="Path to the PDF file")
    parser.add_argument("--title", default=None)
    parser.add_argument("--source", default=None)
    args = parser.parse_args()

    pool = await create_pool()
    embedder = EmbeddingModel()
    try:
        document_id, filename, chunk_count = await ingest_pdf(
            pool, embedder, args.path, title=args.title, source=args.source
        )
    finally:
        await pool.close()

    print(f"Ingested {filename} as {document_id} ({chunk_count} chunks)")


if __name__ == "__main__":
    asyncio.run(main())
