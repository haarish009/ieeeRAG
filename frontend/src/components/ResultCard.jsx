function formatPages(pageStart, pageEnd) {
  if (pageStart == null) return "page unknown";
  if (pageStart === pageEnd) return `p. ${pageStart}`;
  return `p. ${pageStart}–${pageEnd}`;
}

export default function ResultCard({ result, label }) {
  return (
    <article className="result-card">
      <header className="result-card__meta">
        {label != null && <span className="result-card__label">[{label}]</span>}
        <span className="result-card__filename">{result.filename}</span>
        <span className="result-card__pages">{formatPages(result.page_start, result.page_end)}</span>
        <span className="result-card__score">score {result.score.toFixed(3)}</span>
      </header>
      <p className="result-card__content">{result.content}</p>
    </article>
  );
}
