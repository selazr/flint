"use client";

import { useState } from "react";

type EvidenceRow = {
  combination: string;
  outcome: string;
  evidence_level: string;
  dose: string;
};

type Citation = {
  id: number;
  title: string;
  year: number;
  doi?: string | null;
  pmid?: string | null;
};

type EvidenceAnswerResponse = {
  id: number;
  query: string;
  mechanistic_summary?: string | null;
  evidence_table: EvidenceRow[];
  citations: Citation[];
};

const API_URL = "http://localhost:8000/api/v1";

const TAGS = [
  "Prebiotics & Postbiotics",
  "Probiotics",
  "Adaptogens",
  "Caffeine & Nootropics",
  "Plant Proteins",
  "Polyphenols",
  "Omega-3s & Lipids",
  "Functional Mushrooms",
];

export default function HomePage() {
  const [query, setQuery] = useState("");
  const [selectedTag, setSelectedTag] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<EvidenceAnswerResponse | null>(null);

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query }),
      });

      if (!res.ok) {
        throw new Error(`Error ${res.status}`);
      }

      const data = (await res.json()) as EvidenceAnswerResponse;
      setResult(data);
    } catch (err: any) {
      console.error(err);
      setError("No se pudo obtener la respuesta del backend.");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    handleSearch();
  };

  const handleTagClick = (tag: string) => {
    setSelectedTag(tag);
    if (!query) {
      setQuery(`${tag.toLowerCase()} for glucose control`);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4">
          <div className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-full bg-emerald-400" />
            <span className="text-xl font-semibold tracking-tight">Flint-ish</span>
          </div>
          <span className="text-xs text-slate-500">Demo local</span>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-10">
        {/* Hero */}
        <section className="mb-10">
          <h1 className="mb-4 text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            Evidence-Based Nutrition
            <br />
            <span className="text-emerald-600">Insights demo</span>
          </h1>
          <p className="max-w-2xl text-sm text-slate-600 sm:text-base">
            Pregunta sobre compuestos, mecanismos y resultados de salud. Esta demo llama al
            backend FastAPI y muestra una respuesta simulada con tabla de evidencia y citas.
          </p>
        </section>

        {/* Tags */}
        <section className="mb-6 flex flex-wrap gap-2">
          {TAGS.map((tag) => (
            <button
              key={tag}
              type="button"
              onClick={() => handleTagClick(tag)}
              className={`rounded-full border px-3 py-1 text-xs sm:text-sm ${
                selectedTag === tag
                  ? "border-emerald-500 bg-emerald-50 text-emerald-700"
                  : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
              }`}
            >
              {tag}
            </button>
          ))}
        </section>

        {/* Search bar */}
        <section className="mb-8">
          <form
            onSubmit={handleSubmit}
            className="flex flex-col gap-2 sm:flex-row sm:items-center"
          >
            <div className="flex-1">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ask about nutrition science… (e.g., 'prebiotics for glucose control')"
                className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm shadow-sm outline-none ring-emerald-500 focus:ring-1"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="flex items-center justify-center rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-emerald-700 disabled:opacity-60"
            >
              {loading ? "Searching…" : "Search"}
            </button>
          </form>
          {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
        </section>

        {/* Result card */}
        {result && (
          <section className="mb-10">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="mb-4 flex items-center justify-between gap-2">
                <div>
                  <p className="text-xs font-medium uppercase tracking-wide text-emerald-700">
                    Evidence Brief
                  </p>
                  <h2 className="text-lg font-semibold text-slate-900">
                    {result.query || "Result"}
                  </h2>
                </div>
                <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
                  Strong evidence (demo)
                </span>
              </div>

              {/* Mechanistic summary */}
              {result.mechanistic_summary && (
                <div className="mb-6">
                  <h3 className="mb-1 text-sm font-semibold text-slate-900">
                    Mechanistic Summary
                  </h3>
                  <p className="text-sm text-slate-700">{result.mechanistic_summary}</p>
                </div>
              )}

              {/* Evidence table */}
              {result.evidence_table?.length > 0 && (
                <div className="mb-6">
                  <h3 className="mb-2 text-sm font-semibold text-slate-900">
                    Evidence Summary
                  </h3>
                  <div className="overflow-x-auto">
                    <table className="min-w-full text-left text-xs sm:text-sm">
                      <thead>
                        <tr className="border-b bg-slate-50 text-xs font-semibold text-slate-600">
                          <th className="px-3 py-2">Combination</th>
                          <th className="px-3 py-2">Outcome</th>
                          <th className="px-3 py-2">Evidence</th>
                          <th className="px-3 py-2">Dose</th>
                        </tr>
                      </thead>
                      <tbody>
                        {result.evidence_table.map((row, idx) => (
                          <tr key={idx} className="border-b last:border-none">
                            <td className="px-3 py-2">{row.combination}</td>
                            <td className="px-3 py-2">{row.outcome}</td>
                            <td className="px-3 py-2 capitalize">{row.evidence_level}</td>
                            <td className="px-3 py-2">{row.dose}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {/* Citations */}
              {result.citations?.length > 0 && (
                <div>
                  <h3 className="mb-2 text-sm font-semibold text-slate-900">Key Citations</h3>
                  <ol className="list-decimal space-y-1 pl-5 text-xs sm:text-sm text-slate-700">
                    {result.citations.map((c) => (
                      <li key={c.id}>
                        {c.title} ({c.year})
                        {c.doi && (
                          <>
                            {" "}
                            – <span className="text-slate-500">DOI: {c.doi}</span>
                          </>
                        )}
                      </li>
                    ))}
                  </ol>
                </div>
              )}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
