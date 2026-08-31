import bisect
from dataclasses import dataclass

_BREAK_SEQUENCES = ("\n\n", ". ", "\n", " ")
_BREAK_SEARCH_WINDOW = 200


@dataclass
class Chunk:
    index: int
    content: str
    page_start: int
    page_end: int


def _find_break(text: str, target: int) -> int:
    """Find a sentence/paragraph boundary near `target`, searching backward."""
    if target >= len(text):
        return len(text)
    window_start = max(0, target - _BREAK_SEARCH_WINDOW)
    window = text[window_start:target]
    for sep in _BREAK_SEQUENCES:
        pos = window.rfind(sep)
        if pos != -1:
            return window_start + pos + len(sep)
    return target


def chunk_pages(pages: list[tuple[int, str]], chunk_size: int = 1000, overlap: int = 150) -> list[Chunk]:
    """Sliding-window chunker over page-tagged text, tracking source page(s) per chunk."""
    if not pages:
        return []
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    buffer_parts: list[str] = []
    page_starts: list[int] = []
    page_numbers: list[int] = []
    cursor = 0
    for page_num, text in pages:
        page_starts.append(cursor)
        page_numbers.append(page_num)
        buffer_parts.append(text)
        buffer_parts.append("\n")
        cursor += len(text) + 1
    full_text = "".join(buffer_parts)

    def page_for_offset(offset: int) -> int:
        idx = bisect.bisect_right(page_starts, offset) - 1
        idx = max(0, min(idx, len(page_numbers) - 1))
        return page_numbers[idx]

    chunks: list[Chunk] = []
    n = len(full_text)
    start = 0
    index = 0
    while start < n:
        target_end = min(start + chunk_size, n)
        end = target_end if target_end >= n else _find_break(full_text, target_end)
        if end <= start:
            end = target_end
        content = full_text[start:end].strip()
        if content:
            chunks.append(
                Chunk(
                    index=index,
                    content=content,
                    page_start=page_for_offset(start),
                    page_end=page_for_offset(max(end - 1, start)),
                )
            )
            index += 1
        if end >= n:
            break
        start = max(end - overlap, start + 1)

    return chunks
