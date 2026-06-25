import { FormEvent, useEffect, useState } from "react";
import { api, Dataset } from "../api/client";

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");

  const load = () => {
    setLoading(true);
    api.datasets
      .list()
      .then(setDatasets)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const onUpload = async (e: FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      await api.datasets.upload(file, name || file.name);
      setFile(null);
      setName("");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const onDelete = async (id: number) => {
    if (!confirm("Delete dataset and table?")) return;
    await api.datasets.delete(id);
    load();
  };

  return (
    <div>
      <div className="page-header">
        <h2>Datasets</h2>
        <p>Upload CSV files — each becomes a queryable PostgreSQL table in your workspace</p>
      </div>

      <form className="card upload-form" onSubmit={onUpload}>
        <h3>CSV Upload</h3>
        {error && <div className="error">{error}</div>}
        <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        <input
          className="input"
          placeholder="Dataset name (optional)"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        <button className="btn btn-primary" type="submit" disabled={!file || uploading}>
          {uploading ? "Uploading..." : "Upload CSV"}
        </button>
      </form>

      <div className="card">
        <h3>Your Datasets</h3>
        {loading ? (
          <p>Loading...</p>
        ) : datasets.length === 0 ? (
          <p className="muted">No datasets yet. Upload a CSV to get started.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Table</th>
                <th>Rows</th>
                <th>Created</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {datasets.map((d) => (
                <tr key={d.id}>
                  <td>{d.name}</td>
                  <td><code>{d.table_name}</code></td>
                  <td>{d.row_count}</td>
                  <td>{new Date(d.created_at).toLocaleDateString()}</td>
                  <td>
                    <button className="btn btn-danger btn-sm" onClick={() => onDelete(d.id)}>
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
