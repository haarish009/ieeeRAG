from pathlib import Path

from pypdf import PdfReader


def extract_pages(path: str | Path) -> list[tuple[int, str]]:
    """Return (page_number, text) for every page with extractable text, 1-indexed."""
    reader = PdfReader(str(path))
    pages: list[tuple[int, str]] = []
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append((i, text))
    return pages
