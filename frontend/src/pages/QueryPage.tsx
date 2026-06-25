import { FormEvent, useEffect, useState } from "react";
import { api, Dataset, FilterSpec, QueryResult } from "../api/client";
import DataTable from "../components/DataTable";
import FilterBuilder from "../components/FilterBuilder";

export default function QueryPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [sql, setSql] = useState("SELECT * FROM ");
  const [filters, setFilters] = useState<FilterSpec[]>([]);
  const [result, setResult] = useState<QueryResult | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [useCache, setUseCache] = useState(true);

  useEffect(() => {
    api.datasets.list().then(setDatasets);
  }, []);

  const runQuery = async (e?: FormEvent) => {
    e?.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await api.query.execute(sql, filters, useCache);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Query failed");
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h2>SQL Workbook</h2>
        <p>Run read-only SELECT queries with filters and Redis result caching</p>
      </div>

      <div className="card">
        <h3>Tables</h3>
        <div className="chip-row">
          {datasets.map((d) => (
            <button
              key={d.id}
              className="chip"
              type="button"
              onClick={() => setSql(`SELECT * FROM ${d.table_name} LIMIT 100`)}
            >
              {d.table_name}
            </button>
          ))}
        </div>
      </div>

      <form className="card" onSubmit={runQuery}>
        <h3>SQL</h3>
        <textarea
          className="sql-editor"
          value={sql}
          onChange={(e) => setSql(e.target.value)}
          rows={6}
        />
        <FilterBuilder filters={filters} onChange={setFilters} />
        <div className="row">
          <label className="checkbox">
            <input type="checkbox" checked={useCache} onChange={(e) => setUseCache(e.target.checked)} />
            Use query cache
          </label>
          <button className="btn btn-primary" type="submit" disabled={loading}>
            {loading ? "Running..." : "Run Query"}
          </button>
        </div>
        {error && <div className="error">{error}</div>}
        {result && (
          <p className="muted">
            {result.row_count} rows · cache {result.cache_hit ? "hit" : "miss"}
          </p>
        )}
      </form>

      {result && <DataTable columns={result.columns} rows={result.rows} />}
    </div>
  );
}
