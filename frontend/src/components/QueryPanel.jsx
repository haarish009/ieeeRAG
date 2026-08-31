import { useState } from "react";
import { runQuery } from "../api.js";
import ResultCard from "./ResultCard.jsx";

export default function QueryPanel() {
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(5);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [results, setResults] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const response = await runQuery({ question, top_k: Number(topK) });
      setResults(response.results);
    } catch (err) {
      setError(err.message);
      setResults(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <form className="search-form" onSubmit={handleSubmit}>
        <textarea
          placeholder="Ask about the spec…"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          required
          rows={3}
        />
        <div className="search-form__row">
          <label>
            top_k
            <input
              type="number"
              min={1}
              max={50}
              value={topK}
              onChange={(e) => setTopK(e.target.value)}
            />
          </label>
          <button type="submit" disabled={loading}>
            {loading ? "Searching…" : "Search"}
          </button>
        </div>
      </form>

      {error && <p className="status status--error">{error}</p>}

      {results && results.length === 0 && <p className="status">No results.</p>}

      {results && results.length > 0 && (
        <div className="result-list">
          {results.map((result) => (
            <ResultCard key={result.chunk_id} result={result} />
          ))}
        </div>
      )}
    </div>
  );
}
