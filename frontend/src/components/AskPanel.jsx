import { useState } from "react";
import { runAsk } from "../api.js";
import ResultCard from "./ResultCard.jsx";

export default function AskPanel() {
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(5);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [response, setResponse] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setResponse(null);
    try {
      setResponse(await runAsk({ question, top_k: Number(topK) }));
    } catch (err) {
      setError(err.message);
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
            {loading ? "Thinking…" : "Ask"}
          </button>
        </div>
      </form>

      {error && <p className="status status--error">{error}</p>}

      {response && (
        <>
          <p className="answer">{response.answer}</p>
          {response.sources.length > 0 && (
            <div className="result-list">
              <h3 className="result-list__heading">Sources</h3>
              {response.sources.map((source, index) => (
                <ResultCard key={source.chunk_id} result={source} label={index + 1} />
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
