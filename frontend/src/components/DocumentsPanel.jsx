import { useEffect, useState } from "react";
import { deleteDocument, ingestDocument, listDocuments } from "../api.js";

const EMPTY_FORM = { path: "", title: "", source: "" };

export default function DocumentsPanel() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [listError, setListError] = useState(null);

  const [form, setForm] = useState(EMPTY_FORM);
  const [ingesting, setIngesting] = useState(false);
  const [ingestError, setIngestError] = useState(null);
  const [ingestMessage, setIngestMessage] = useState(null);

  async function refresh() {
    setLoading(true);
    setListError(null);
    try {
      setDocuments(await listDocuments());
    } catch (err) {
      setListError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleIngest(event) {
    event.preventDefault();
    setIngesting(true);
    setIngestError(null);
    setIngestMessage(null);
    try {
      const body = {
        path: form.path.trim(),
        title: form.title.trim() || null,
        source: form.source.trim() || null,
      };
      const result = await ingestDocument(body);
      setIngestMessage(`${result.filename} ingested (${result.chunk_count} chunks)`);
      setForm(EMPTY_FORM);
      await refresh();
    } catch (err) {
      setIngestError(err.message);
    } finally {
      setIngesting(false);
    }
  }

  async function handleDelete(id) {
    try {
      await deleteDocument(id);
      await refresh();
    } catch (err) {
      setListError(err.message);
    }
  }

  return (
    <section className="panel">
      <h2 className="panel__title">Documents</h2>

      <form className="ingest-form" onSubmit={handleIngest}>
        <input
          type="text"
          placeholder="data/pdfs/802.11-2020.pdf"
          value={form.path}
          onChange={(e) => setForm({ ...form, path: e.target.value })}
          required
        />
        <input
          type="text"
          placeholder="Title (optional)"
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
        />
        <input
          type="text"
          placeholder="Source (optional)"
          value={form.source}
          onChange={(e) => setForm({ ...form, source: e.target.value })}
        />
        <button type="submit" disabled={ingesting}>
          {ingesting ? "Ingesting…" : "Ingest"}
        </button>
      </form>
      {ingestError && <p className="status status--error">{ingestError}</p>}
      {ingestMessage && <p className="status status--success">{ingestMessage}</p>}

      {loading && <p className="status">Loading documents…</p>}
      {listError && <p className="status status--error">{listError}</p>}

      {!loading && !listError && documents.length === 0 && (
        <p className="status">No documents ingested yet.</p>
      )}

      {documents.length > 0 && (
        <table className="documents-table">
          <thead>
            <tr>
              <th>Filename</th>
              <th>Title</th>
              <th>Chunks</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {documents.map((doc) => (
              <tr key={doc.id}>
                <td>{doc.filename}</td>
                <td>{doc.title || "—"}</td>
                <td>{doc.chunk_count}</td>
                <td>
                  <button type="button" className="button--link" onClick={() => handleDelete(doc.id)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
