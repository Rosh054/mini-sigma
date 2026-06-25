import { FormEvent, useEffect, useState } from "react";
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
} from "recharts";
import { api, Dashboard, FilterSpec } from "../api/client";
import FilterBuilder from "../components/FilterBuilder";
import DataTable from "../components/DataTable";

type Widget = {
  id: string;
  title: string;
  type: "table" | "bar" | "line" | "metric";
  sql: string;
  x_field?: string;
  y_field?: string;
  filters: FilterSpec[];
};

type WidgetResult = {
  widget: Widget;
  data?: { columns: string[]; rows: Record<string, unknown>[] };
  error?: string;
};

export default function DashboardsPage() {
  const [dashboards, setDashboards] = useState<Dashboard[]>([]);
  const [name, setName] = useState("Revenue Overview");
  const [widgets, setWidgets] = useState<Widget[]>([
    {
      id: "w1",
      title: "Revenue by Region",
      type: "bar",
      sql: "",
      x_field: "region",
      y_field: "revenue",
      filters: [],
    },
  ]);
  const [globalFilters, setGlobalFilters] = useState<FilterSpec[]>([]);
  const [runResults, setRunResults] = useState<WidgetResult[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);

  const load = () => api.dashboards.list().then(setDashboards);
  useEffect(() => {
    load();
    api.datasets.list().then((ds) => {
      if (ds[0]) {
        setWidgets((w) =>
          w.map((widget) =>
            widget.sql
              ? widget
              : {
                  ...widget,
                  sql: `SELECT region, SUM(revenue) AS revenue FROM ${ds[0].table_name} GROUP BY region`,
                }
          )
        );
      }
    });
  }, []);

  const save = async (e: FormEvent) => {
    e.preventDefault();
    const payload = { name, widgets, filters: globalFilters };
    if (selectedId) await api.dashboards.update(selectedId, payload);
    else await api.dashboards.create({ ...payload, description: "Built in Mini Sigma" });
    load();
  };

  const run = async () => {
    if (!selectedId) return;
    const res = await api.dashboards.run(selectedId);
    setRunResults(res.widgets as WidgetResult[]);
  };

  return (
    <div>
      <div className="page-header">
        <h2>Dashboard Builder</h2>
        <p>Compose SQL-driven widgets with global filters and chart visualizations</p>
      </div>

      <div className="card">
        <h3>Saved Dashboards</h3>
        <div className="chip-row">
          {dashboards.map((d) => (
            <button
              key={d.id}
              className={`chip ${selectedId === d.id ? "active" : ""}`}
              type="button"
              onClick={() => {
                setSelectedId(d.id);
                setName(d.name);
                setWidgets(JSON.parse(d.widgets_json));
                setGlobalFilters(JSON.parse(d.filters_json));
              }}
            >
              {d.name}
            </button>
          ))}
        </div>
      </div>

      <form className="card" onSubmit={save}>
        <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
        {widgets.map((w, i) => (
          <div key={w.id} className="widget-editor">
            <input
              className="input"
              value={w.title}
              onChange={(e) => {
                const next = [...widgets];
                next[i] = { ...w, title: e.target.value };
                setWidgets(next);
              }}
            />
            <select
              className="select"
              value={w.type}
              onChange={(e) => {
                const next = [...widgets];
                next[i] = { ...w, type: e.target.value as Widget["type"] };
                setWidgets(next);
              }}
            >
              <option value="table">Table</option>
              <option value="bar">Bar</option>
              <option value="line">Line</option>
              <option value="metric">Metric</option>
            </select>
            <textarea
              className="sql-editor"
              rows={3}
              value={w.sql}
              onChange={(e) => {
                const next = [...widgets];
                next[i] = { ...w, sql: e.target.value };
                setWidgets(next);
              }}
            />
          </div>
        ))}
        <FilterBuilder filters={globalFilters} onChange={setGlobalFilters} label="Global filters" />
        <div className="row">
          <button className="btn btn-primary" type="submit">
            Save Dashboard
          </button>
          <button className="btn btn-secondary" type="button" onClick={run} disabled={!selectedId}>
            Run Dashboard
          </button>
        </div>
      </form>

      {runResults.map((item, idx) => (
        <div className="card" key={idx}>
          <h3>{item.widget.title}</h3>
          {item.error && <div className="error">{item.error}</div>}
          {item.data && item.widget.type === "table" && (
            <DataTable columns={item.data.columns} rows={item.data.rows} />
          )}
          {item.data && item.widget.type === "bar" && item.widget.x_field && item.widget.y_field && (
            <ResponsiveContainer width="100%" height={280}>
              <BarChart data={item.data.rows}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey={item.widget.x_field} />
                <YAxis />
                <Tooltip />
                <Bar dataKey={item.widget.y_field} fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          )}
          {item.data && item.widget.type === "line" && item.widget.x_field && item.widget.y_field && (
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={item.data.rows}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey={item.widget.x_field} />
                <YAxis />
                <Tooltip />
                <Line dataKey={item.widget.y_field} stroke="#10b981" />
              </LineChart>
            </ResponsiveContainer>
          )}
          {item.data && item.widget.type === "metric" && item.widget.y_field && item.data.rows[0] && (
            <div className="metric-value">{String(item.data.rows[0][item.widget.y_field])}</div>
          )}
        </div>
      ))}
    </div>
  );
}
