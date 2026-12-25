const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options) {
  const res = await fetch(`${BASE}/api/resumes${path}`, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : "Check your input and try again.");
  }
  return res.status === 204 ? null : res.json();
}

const json = (body) => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export function upload(file) {
  const form = new FormData();
  form.append("file", file);
  return request("", { method: "POST", body: form });
}
export const analyze = (id, job_description) => request(`/${id}/analysis`, json({ job_description }));
export const chat = (id, body) => request(`/${id}/chat`, json(body));
export const remove = (id) => request(`/${id}`, { method: "DELETE" });
