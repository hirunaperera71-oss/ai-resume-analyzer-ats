import { useState } from "react";
import * as api from "./api/client.js";
import Chat from "./components/Chat.jsx";
import Dashboard from "./components/Dashboard.jsx";

export default function App() {
  const [file, setFile] = useState(null);
  const [job, setJob] = useState("");
  const [result, setResult] = useState(null); // { id, job, report }
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function run() {
    setBusy(true);
    setError("");
    let id;
    try {
      id = (await api.upload(file)).resume_id;
      const report = await api.analyze(id, job);
      if (result) api.remove(result.id).catch(() => {});
      setResult({ id, job, report });
    } catch (e) {
      if (id) api.remove(id).catch(() => {});
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50 p-4 text-slate-800">
      <div className="mx-auto max-w-3xl space-y-4">
        <h1 className="text-2xl font-bold">AI Resume Analyzer &amp; ATS Checker</h1>
        <section className="space-y-3 rounded-xl bg-white p-4 shadow">
          <input type="file" accept=".pdf,.docx" onChange={(e) => setFile(e.target.files[0])} />
          <textarea className="h-40 w-full rounded border p-2" value={job}
            placeholder="Paste the job description (at least 50 characters)"
            onChange={(e) => setJob(e.target.value)} />
          <button className="rounded bg-indigo-600 px-4 py-2 text-white disabled:opacity-50"
            disabled={busy || !file || job.trim().length < 50} onClick={run}>
            {busy ? "Analyzing…" : "Analyze"}
          </button>
          {error && <p role="alert" className="text-red-600">{error}</p>}
        </section>
        {result && <Dashboard report={result.report} />}
        {result && <Chat key={result.id} id={result.id} job={result.job} />}
      </div>
    </main>
  );
}
