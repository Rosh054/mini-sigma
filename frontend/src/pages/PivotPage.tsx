import { FormEvent, useEffect, useState } from "react";
import { api, Dataset, FilterSpec, QueryResult } from "../api/client";
import DataTable from "../components/DataTable";
import FilterBuilder from "../components/FilterBuilder";

export default function PivotPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [datasetId, setDatasetId] = useState<number | "">("");
  const [rowField, setRowField] = useState("region");
  const [columnField, setColumnField] = useState("month");
  const [valueField, setValueField] = useState("revenue");
  const [agg, setAgg] = useState("sum");
  const [filters, setFilters] = useState<FilterSpec[]>([]);
  const [result, setResult] = useState<QueryResult | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.datasets.list().then((ds) => {
      setDatasets(ds);
      if (ds[0]) setDatasetId(ds[0].id);
    });
  }, []);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!datasetId) return;
    setError("");
    try {
      const data = await api.pivot.build({
        dataset_id: Number(datasetId),
        row_field: rowField,
        column_field: columnField,
        value_field: valueField,
        agg,
        filters,
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Pivot failed");
    }
  };

  return (
    <div>
      <div className="page-header">
        <h2>Pivot Tables</h2>
        <p>Cross-tabulate dimensions with aggregations — Sigma-style exploratory analytics</p>
      </div>

      <form className="card grid-form" onSubmit={onSubmit}>
        <label>Dataset</label>
        <select
          className="select"
          value={datasetId}
          onChange={(e) => setDatasetId(e.target.value ? Number(e.target.value) : "")}
        >
          {datasets.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>
        <label>Row field</label>
        <input className="input" value={rowField} onChange={(e) => setRowField(e.target.value)} />
        <label>Column field</label>
        <input className="input" value={columnField} onChange={(e) => setColumnField(e.target.value)} />
        <label>Value field</label>
        <input className="input" value={valueField} onChange={(e) => setValueField(e.target.value)} />
        <label>Aggregation</label>
        <select className="select" value={agg} onChange={(e) => setAgg(e.target.value)}>
          {["sum", "avg", "count", "min", "max"].map((a) => (
            <option key={a} value={a}>
              {a}
            </option>
          ))}
        </select>
        <div className="full-width">
          <FilterBuilder filters={filters} onChange={setFilters} />
        </div>
        <button className="btn btn-primary" type="submit">
          Build Pivot
        </button>
        {error && <div className="error full-width">{error}</div>}
      </form>

      {result && <DataTable columns={result.columns} rows={result.rows} />}
    </div>
  );
}
