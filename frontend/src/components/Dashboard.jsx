const COLORS = {
  met: "bg-green-100 text-green-800",
  partial: "bg-amber-100 text-amber-800",
  missing: "bg-red-100 text-red-800",
};
const Card = ({ title, children }) => (
  <section className="rounded-xl bg-white p-4 shadow">
    <h2 className="mb-2 font-semibold">{title}</h2>
    {children}
  </section>
);

export default function Dashboard({ report }) {
  return (
    <>
      <Card title="Match score">
        <div className="flex items-center gap-4">
          <div className="grid h-24 w-24 shrink-0 place-items-center rounded-full"
            style={{ background: `conic-gradient(#4f46e5 ${report.score}%, #e2e8f0 0)` }}>
            <div className="grid h-18 w-18 place-items-center rounded-full bg-white text-xl font-bold">
              {report.score}%
            </div>
          </div>
          <p>{report.summary}</p>
        </div>
      </Card>
      <Card title="Skills and keywords">
        {Object.keys(COLORS).map((status) => (
          <div key={status} className="mb-2 flex flex-wrap items-center gap-2">
            <span className="w-16 text-sm capitalize">{status}</span>
            {report.matches.filter((m) => m.status === status).map((m) => (
              <span key={m.name} title={m.evidence} className={`rounded-full px-3 py-1 text-sm ${COLORS[status]}`}>
                {m.name}
              </span>
            ))}
          </div>
        ))}
      </Card>
      <Card title="Section feedback">
        {report.sections.map((s) => (
          <div key={s.section} className="mb-3">
            <h3 className="font-medium capitalize">{s.section}</h3>
            <p>{s.feedback}</p>
            <ul className="list-disc pl-5 text-sm">{s.tips.map((t) => <li key={t}>{t}</li>)}</ul>
          </div>
        ))}
      </Card>
      <Card title="Suggested rewrites">
        {report.rewrites.map((r) => (
          <div key={r.original} className="mb-3 text-sm">
            <p className="text-slate-500 line-through">{r.original}</p>
            <p className="font-medium">{r.improved}</p>
            <p className="italic">{r.reason}</p>
          </div>
        ))}
      </Card>
    </>
  );
}
