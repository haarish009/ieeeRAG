import os

# Small chunks keep each page's distinctive marker text from being diluted by
# shared filler in the embedding, which is what makes retrieval able to tell
# pages apart below. Must be set before app.config.get_settings() is first
# called, so this runs before any `from app...` import anywhere in the suite
# (conftest.py is always collected before test modules).
os.environ["CHUNK_SIZE"] = "400"
os.environ["CHUNK_OVERLAP"] = "60"

from pathlib import Path

import asyncpg
import pytest
import pytest_asyncio
from fpdf import FPDF
from pgvector.asyncpg import register_vector
from testcontainers.community.postgres import PostgresContainer

REPO_ROOT = Path(__file__).resolve().parent.parent

# A little shared filler plus a distinctive, repeated marker per page. Enough
# filler to force multiple chunks across 3 pages, but not so much that it
# drowns out the marker in a small (384-dim) embedding model.
FILLER = "The quick brown fox jumps over the lazy dog near the wireless access point. " * 3
PAGE_MARKERS = {1: "ALPHA", 2: "GAMMA", 3: "BETA"}


@pytest.fixture(scope="session")
def fixture_pdf_path(tmp_path_factory) -> str:
    pdf = FPDF()
    pdf.set_font("Helvetica", size=12)
    for page_num in sorted(PAGE_MARKERS):
        marker = PAGE_MARKERS[page_num]
        pdf.add_page()
        pdf.multi_cell(
            0,
            10,
            f"{FILLER} Topic marker {marker} is the specific subject of this page. "
            f"Topic marker {marker} appears throughout. {FILLER}",
        )

    out_path = tmp_path_factory.mktemp("fixtures") / "sample.pdf"
    pdf.output(str(out_path))
    return str(out_path)


@pytest.fixture(scope="session")
def postgres_container():
    with PostgresContainer("pgvector/pgvector:pg16") as container:
        yield container


@pytest_asyncio.fixture()
async def db_pool(postgres_container):
    dsn = postgres_container.get_connection_url(driver=None)

    # CREATE EXTENSION vector must run before register_vector can look up the
    # 'vector' type, so apply the schema on a plain (uncodec'd) pool first.
    schema_pool = await asyncpg.create_pool(dsn=dsn, min_size=1, max_size=1)
    async with schema_pool.acquire() as conn:
        await conn.execute((REPO_ROOT / "sql" / "init.sql").read_text())
    await schema_pool.close()

    async def init_connection(conn: asyncpg.Connection) -> None:
        await register_vector(conn)

    pool = await asyncpg.create_pool(dsn=dsn, init=init_connection, min_size=1, max_size=5)
    try:
        yield pool
    finally:
        async with pool.acquire() as conn:
            await conn.execute("TRUNCATE documents, chunks RESTART IDENTITY CASCADE")
        await pool.close()
