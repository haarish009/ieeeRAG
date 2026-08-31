import pytest

from app.chunking import chunk_pages


def test_single_short_page_produces_one_chunk():
    pages = [(1, "Hello world, this is a short page.")]
    chunks = chunk_pages(pages, chunk_size=1000, overlap=150)

    assert len(chunks) == 1
    assert chunks[0].page_start == 1
    assert chunks[0].page_end == 1
    assert chunks[0].content == "Hello world, this is a short page."


def test_chunks_track_page_boundaries():
    pages = [
        (1, "Alpha sentence content. " * 40),
        (2, "Bravo sentence content. " * 40),
        (3, "Charlie sentence content. " * 40),
    ]
    chunks = chunk_pages(pages, chunk_size=500, overlap=100)

    assert len(chunks) > 3
    for chunk in chunks:
        assert 1 <= chunk.page_start <= 3
        assert 1 <= chunk.page_end <= 3
        assert chunk.page_start <= chunk.page_end
        assert chunk.content == chunk.content.strip()
        assert chunk.content

    seen_pages = {c.page_start for c in chunks} | {c.page_end for c in chunks}
    assert seen_pages == {1, 2, 3}


def test_chunk_indices_are_sequential():
    pages = [(1, "word " * 500)]
    chunks = chunk_pages(pages, chunk_size=300, overlap=50)

    assert [c.index for c in chunks] == list(range(len(chunks)))


def test_empty_pages_returns_no_chunks():
    assert chunk_pages([], chunk_size=1000, overlap=150) == []


def test_overlap_must_be_smaller_than_chunk_size():
    with pytest.raises(ValueError):
        chunk_pages([(1, "text")], chunk_size=100, overlap=100)
