type Props = {
  columns: string[];
  rows: Record<string, unknown>[];
};

export default function DataTable({ columns, rows }: Props) {
  return (
    <div className="card table-wrap">
      <table>
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 200).map((row, i) => (
            <tr key={i}>
              {columns.map((c) => (
                <td key={c}>{String(row[c] ?? "")}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 200 && <p className="muted">Showing first 200 of {rows.length} rows</p>}
    </div>
  );
}
