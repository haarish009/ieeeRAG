const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      // response wasn't JSON; fall back to statusText
    }
    throw new Error(detail);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const listDocuments = () => request("/documents");

export const ingestDocument = (body) =>
  request("/ingest", { method: "POST", body: JSON.stringify(body) });

export const deleteDocument = (id) => request(`/documents/${id}`, { method: "DELETE" });

export const runQuery = (body) => request("/query", { method: "POST", body: JSON.stringify(body) });

export const runAsk = (body) => request("/ask", { method: "POST", body: JSON.stringify(body) });
