import { useState } from "react";
import DocumentsPanel from "./components/DocumentsPanel.jsx";
import QueryPanel from "./components/QueryPanel.jsx";
import AskPanel from "./components/AskPanel.jsx";

export default function App() {
  const [tab, setTab] = useState("query");

  return (
    <div className="app">
      <header className="app__header">
        <h1>802.11 RAG</h1>
      </header>

      <main className="app__main">
        <DocumentsPanel />

        <section className="panel">
          <div className="tabs">
            <button
              type="button"
              className={tab === "query" ? "tab tab--active" : "tab"}
              onClick={() => setTab("query")}
            >
              Query
            </button>
            <button
              type="button"
              className={tab === "ask" ? "tab tab--active" : "tab"}
              onClick={() => setTab("ask")}
            >
              Ask
            </button>
          </div>

          {tab === "query" ? <QueryPanel /> : <AskPanel />}
        </section>
      </main>
    </div>
  );
}
