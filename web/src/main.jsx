import { useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const SAMPLES = [
  "How many credits is the Design Thinking course?",
  "What is the course code of Chemistry-I?",
  "What is the hostel fee for this program?",
];
const STOP = new Set("what which how many much the this that for and are does is of in a an to".split(" "));

// Marks the words from the question inside a passage
function Highlight({ text, question }) {
  const words = (question.toLowerCase().match(/[a-z0-9]+/g) || []).filter(w => w.length > 2 && !STOP.has(w));
  if (!words.length) return text;
  const parts = text.split(new RegExp(`\\b(${words.join("|")})\\b`, "gi"));
  return parts.map((p, i) => (i % 2 ? <mark key={i}>{p}</mark> : p));
}

// Turns **text** from the model into bold text
const bold = t => t.split("**").map((p, i) => (i % 2 ? <strong key={i}>{p}</strong> : p));

function Result({ item }) {
  const [open, setOpen] = useState(0);
  return (
    <article>
      <h2 className="you">{item.question}</h2>
      <div className="bot">
        <p className="answer">{bold(item.answer)}</p>
        <div className="meta">
          <span>⏱ {item.seconds} s</span><span>💾 {item.memory} MB</span><span>🔎 {item.mode === "bm25" ? "Keyword" : "Hybrid"}</span>
        </div>
        <div className="tabs">
          {item.passages.map((c, i) => (
            <button key={i} aria-pressed={open === i} onClick={() => setOpen(i)}>📄 PDF page {c.page}</button>
          ))}
        </div>
        <blockquote><Highlight text={item.passages[open].text} question={item.question} /></blockquote>
      </div>
    </article>
  );
}

function App() {
  const [question, setQuestion] = useState("");
  const [mode, setMode] = useState("bm25");
  const [items, setItems] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function ask(q) {
    if (!q.trim() || busy) return;
    setQuestion(q); setBusy(true); setError("");
    try {
      const res = await fetch("/api/ask", { method: "POST", body: JSON.stringify({ question: q, mode }) });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      setItems(old => [{ ...data, question: q, mode, id: Date.now() }, ...old]);
      setQuestion("");
    } catch (e) {
      setError(`Could not get an answer. Check that llama-server is running. (${e.message})`);
    }
    setBusy(false);
  }

  return (
    <div className="app">
      <aside>
        <div className="logo">📘</div>
        <h1>Ask your syllabus</h1>
        <p>AI&DS model curriculum, answered on your own laptop.</p>
        <span className="badge">● No cloud model</span>
        <h3>Search method</h3>
        {[["bm25", "Keyword search", "Matches exact words"], ["hybrid", "Hybrid search", "Matches words and meaning"]].map(([id, label, hint]) => (
          <button key={id} className="mode" aria-pressed={mode === id} onClick={() => setMode(id)}><b>{label}</b><small>{hint}</small></button>
        ))}
        {items.length > 0 && <button className="clear" onClick={() => setItems([])}>Clear history</button>}
      </aside>
      <main>
        <section>
          {items.length === 0 && !busy && (
            <div className="welcome">
              <h2>What would you like to know?</h2>
              <p>Pick a question or type your own.</p>
            </div>
          )}
          <div className="samples">
            {SAMPLES.map(q => <button key={q} disabled={busy} onClick={() => ask(q)}>{q}</button>)}
          </div>
          {busy && <div className="loading" role="status"><i /><i /><i /> Reading the matching pages</div>}
          {error && <p className="error" role="alert">{error}</p>}
          {items.map(item => <Result key={item.id} item={item} />)}
        </section>
        <div className="ask">
          <input autoFocus value={question} placeholder="Ask your question" aria-label="Ask your question"
            onChange={e => setQuestion(e.target.value)} onKeyDown={e => e.key === "Enter" && ask(question)} />
          <button onClick={() => ask(question)} disabled={busy || !question.trim()}>{busy ? "Searching" : "Ask"}</button>
        </div>
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
