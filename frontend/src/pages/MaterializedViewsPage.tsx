import { FormEvent, useEffect, useState } from "react";
import { api, MaterializedView } from "../api/client";

export default function MaterializedViewsPage() {
  const [views, setViews] = useState<MaterializedView[]>([]);
  const [name, setName] = useState("Revenue Summary MV");
  const [sql, setSql] = useState("");
  const [error, setError] = useState("");

  const load = () => api.materializedViews.list().then(setViews);
  useEffect(() => {
    load();
    api.datasets.list().then((ds) => {
      if (ds[0] && !sql) {
        setSql(
          `SELECT region, category, SUM(revenue) AS total_revenue FROM ${ds[0].table_name} GROUP BY region, category`
        );
      }
    });
  }, []);

  const onCreate = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await api.materializedViews.create(name, sql);
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Create failed");
    }
  };

  return (
    <div>
      <div className="page-header">
        <h2>Materialized Views</h2>
        <p>Pre-compute expensive aggregations for faster dashboard queries</p>
      </div>

      <form className="card" onSubmit={onCreate}>
        <h3>Create Materialized View</h3>
        <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
        <textarea className="sql-editor" rows={5} value={sql} onChange={(e) => setSql(e.target.value)} />
        <button className="btn btn-primary" type="submit">
          Create MV
        </button>
        {error && <div className="error">{error}</div>}
      </form>

      <div className="card">
        <h3>Your Materialized Views</h3>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>View</th>
              <th>Last Refreshed</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {views.map((v) => (
              <tr key={v.id}>
                <td>{v.name}</td>
                <td><code>{v.view_name}</code></td>
                <td>{v.last_refreshed_at ? new Date(v.last_refreshed_at).toLocaleString() : "—"}</td>
                <td className="row">
                  <button className="btn btn-secondary btn-sm" onClick={() => api.materializedViews.refresh(v.id).then(load)}>
                    Refresh
                  </button>
                  <button className="btn btn-danger btn-sm" onClick={() => api.materializedViews.delete(v.id).then(load)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
