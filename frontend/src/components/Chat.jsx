import { useState } from "react";
import * as api from "../api/client.js";

export default function Chat({ id, job }) {
  const [history, setHistory] = useState([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function send() {
    const q = question.trim();
    if (!q || busy) return;
    setBusy(true);
    setError("");
    try {
      const { answer } = await api.chat(id, { question: q, job_description: job, history: history.slice(-6) });
      setHistory([...history, { role: "user", text: q }, { role: "assistant", text: answer.slice(0, 4000) }]);
      setQuestion("");
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="space-y-2 rounded-xl bg-white p-4 shadow">
      <h2 className="font-semibold">Chat with your resume</h2>
      {history.map((m, i) => (
        <p key={i} className={`whitespace-pre-wrap rounded-lg p-2 ${m.role === "user" ? "ml-8 bg-indigo-50" : "mr-8 bg-slate-100"}`}>
          {m.text}
        </p>
      ))}
      <div className="flex gap-2">
        <input className="min-w-0 flex-1 rounded border p-2" value={question} maxLength={1000}
          placeholder="How can I highlight my backend experience?"
          onChange={(e) => setQuestion(e.target.value)} onKeyDown={(e) => e.key === "Enter" && send()} />
        <button className="rounded bg-indigo-600 px-4 text-white disabled:opacity-50" disabled={busy} onClick={send}>
          {busy ? "…" : "Send"}
        </button>
      </div>
      {error && <p role="alert" className="text-red-600">{error}</p>}
    </section>
  );
}
