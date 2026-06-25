# Mini Sigma

A local-first, Sigma-inspired analytics workbook: **CSV upload**, **SQL query engine**, **dashboard builder**, **pivot tables**, **filters**, **Redis caching**, **PostgreSQL materialized views**, and **multi-user workspaces**.

**Stack:** FastAPI · PostgreSQL · Redis · React · TypeScript · Recharts · Pandas · Docker Compose

> **100% free.** Runs entirely on your machine — no cloud spend required.

---

## Features

| Feature | Description |
|---------|-------------|
| **CSV Upload** | Ingest CSV files into per-user PostgreSQL tables with schema inference |
| **Query Engine** | Read-only SELECT execution with table allowlisting |
| **SQL Workbook** | Interactive SQL editor with result tables |
| **Dashboard Builder** | Save SQL-driven widgets (table, bar, line, metric) |
| **Pivot Tables** | Row/column/value pivots with sum/avg/count/min/max |
| **Filters** | Column filters on queries, pivots, and dashboards |
| **Caching** | Redis-backed query result cache (TTL 5 min) |
| **Materialized Views** | Create/refresh/drop PostgreSQL MVs for pre-aggregated data |
| **Multi-user** | JWT auth; isolated schemas (`u_{user_id}`) per account |

---

## Quick Start

```bash
cd mini-sigma
make up
make seed
```

| Service | URL |
|---------|-----|
| **App** | http://localhost:5175 |
| **API** | http://localhost:8002 |
| **Swagger** | http://localhost:8002/docs |
| **PostgreSQL** | localhost:5435 (`minisigma` / `minisigma`) |
| **Redis** | localhost:6381 |

**Demo login:** `analyst@demo.com` / `demo1234`

---

## Makefile

```bash
make up      # start stack
make seed    # demo users + sample sales CSV
make test    # pytest in backend container
make logs    # tail logs
make reset   # wipe volumes and re-seed
```

---

## Architecture

```mermaid
graph LR
    FE[React :5175] --> BE[FastAPI :8002]
    BE --> PG[(PostgreSQL :5435)]
    BE --> RD[(Redis :6381)]
```

Each user gets a dedicated PostgreSQL schema. Uploaded CSVs become tables; queries are validated (SELECT-only) and cached in Redis. Dashboards store widget SQL + global filters as JSON.

---

## Project Structure

```
mini-sigma/
├── backend/app/
│   ├── api/              # REST routes
│   ├── services/         # query engine, pivot, cache, MVs
│   ├── models/           # users, datasets, dashboards
│   └── seed/             # demo data
├── frontend/src/
│   ├── pages/            # Datasets, SQL, Pivot, Dashboards, MVs
│   └── components/       # filters, data table
├── docker-compose.yml
└── Makefile
```

---

## Resume Bullet Ideas

- Built a Sigma-style analytics workbook with CSV ingestion, read-only SQL engine, pivot tables, dashboard builder, Redis query caching, and PostgreSQL materialized views with per-user schema isolation.
- Implemented JWT multi-tenant workspaces, filter-aware query execution, and Recharts dashboard widgets over a FastAPI + React stack.

---

## License

MIT — portfolio / educational use.
