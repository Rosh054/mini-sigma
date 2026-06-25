const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8002";

function getToken(): string | null {
  return localStorage.getItem("mini_sigma_token");
}

export function setToken(token: string | null) {
  if (token) localStorage.setItem("mini_sigma_token", token);
  else localStorage.removeItem("mini_sigma_token");
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {
    ...(options?.headers as Record<string, string>),
  };
  if (!(options?.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail));
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export type User = { id: number; email: string; name: string };
export type Dataset = {
  id: number;
  name: string;
  table_name: string;
  schema_json: string;
  row_count: number;
  created_at: string;
};
export type QueryResult = {
  columns: string[];
  rows: Record<string, unknown>[];
  row_count: number;
  cache_hit: boolean;
  sql: string;
};
export type FilterSpec = { column: string; operator: string; value: unknown };
export type Dashboard = {
  id: number;
  name: string;
  description: string | null;
  widgets_json: string;
  filters_json: string;
  created_at: string;
  updated_at: string;
};
export type MaterializedView = {
  id: number;
  name: string;
  view_name: string;
  sql_query: string;
  last_refreshed_at: string | null;
  created_at: string;
};

export const api = {
  login: (email: string, password: string) =>
    request<{ access_token: string }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  register: (email: string, name: string, password: string) =>
    request<User>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, name, password }),
    }),
  me: () => request<User>("/api/auth/me"),
  datasets: {
    list: () => request<Dataset[]>("/api/datasets"),
    upload: async (file: File, name: string) => {
      const form = new FormData();
      form.append("file", file);
      form.append("name", name);
      return request<{ dataset: Dataset }>("/api/datasets/upload", { method: "POST", body: form });
    },
    delete: (id: number) => request<void>(`/api/datasets/${id}`, { method: "DELETE" }),
  },
  query: {
    execute: (sql: string, filters: FilterSpec[] = [], useCache = true) =>
      request<QueryResult>("/api/query/execute", {
        method: "POST",
        body: JSON.stringify({ sql, filters, use_cache: useCache }),
      }),
  },
  pivot: {
    build: (payload: {
      dataset_id?: number;
      sql?: string;
      row_field: string;
      column_field: string;
      value_field: string;
      agg?: string;
      filters?: FilterSpec[];
    }) =>
      request<QueryResult>("/api/pivot/build", {
        method: "POST",
        body: JSON.stringify(payload),
      }),
  },
  dashboards: {
    list: () => request<Dashboard[]>("/api/dashboards"),
    create: (payload: {
      name: string;
      description?: string;
      widgets: unknown[];
      filters: FilterSpec[];
    }) =>
      request<Dashboard>("/api/dashboards", { method: "POST", body: JSON.stringify(payload) }),
    update: (id: number, payload: Record<string, unknown>) =>
      request<Dashboard>(`/api/dashboards/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
    run: (id: number) => request<{ widgets: unknown[] }>(`/api/dashboards/${id}/run`, { method: "POST" }),
    delete: (id: number) => request<void>(`/api/dashboards/${id}`, { method: "DELETE" }),
  },
  materializedViews: {
    list: () => request<MaterializedView[]>("/api/materialized-views"),
    create: (name: string, sql: string) =>
      request<MaterializedView>("/api/materialized-views", {
        method: "POST",
        body: JSON.stringify({ name, sql }),
      }),
    refresh: (id: number) =>
      request<MaterializedView>(`/api/materialized-views/${id}/refresh`, { method: "POST" }),
    delete: (id: number) =>
      request<void>(`/api/materialized-views/${id}`, { method: "DELETE" }),
  },
};
