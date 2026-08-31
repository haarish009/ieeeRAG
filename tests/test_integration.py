from httpx import ASGITransport, AsyncClient

from app.embeddings import EmbeddingModel
from app.ingest import ingest_pdf
from app.main import app

# Matches tests/conftest.py: page 3 carries the "BETA" marker.
EXPECTED_MARKER_PAGE = 3


async def test_query_hits_the_right_page(db_pool, fixture_pdf_path):
    embedder = EmbeddingModel()

    document_id, _filename, chunk_count = await ingest_pdf(db_pool, embedder, fixture_pdf_path, title="Fixture Doc")
    assert chunk_count > 0

    app.state.pool = db_pool
    app.state.embedder = embedder

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/query",
            json={"question": "What does the document say about topic marker BETA?", "top_k": 3},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["results"], "expected at least one retrieved chunk"

    top_result = data["results"][0]
    assert top_result["document_id"] == str(document_id)
    assert EXPECTED_MARKER_PAGE in (top_result["page_start"], top_result["page_end"])
    assert "BETA" in top_result["content"]
