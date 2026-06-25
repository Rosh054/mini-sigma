import { FilterSpec } from "../api/client";

type Props = {
  filters: FilterSpec[];
  onChange: (filters: FilterSpec[]) => void;
  label?: string;
};

export default function FilterBuilder({ filters, onChange, label = "Filters" }: Props) {
  const add = () => onChange([...filters, { column: "", operator: "eq", value: "" }]);
  const update = (i: number, patch: Partial<FilterSpec>) => {
    const next = [...filters];
    next[i] = { ...next[i], ...patch };
    onChange(next);
  };
  const remove = (i: number) => onChange(filters.filter((_, idx) => idx !== i));

  return (
    <div className="filter-builder">
      <div className="row">
        <strong>{label}</strong>
        <button type="button" className="btn btn-secondary btn-sm" onClick={add}>
          + Filter
        </button>
      </div>
      {filters.map((f, i) => (
        <div className="filter-row" key={i}>
          <input
            className="input"
            placeholder="Column"
            value={f.column}
            onChange={(e) => update(i, { column: e.target.value })}
          />
          <select
            className="select"
            value={f.operator}
            onChange={(e) => update(i, { operator: e.target.value })}
          >
            <option value="eq">equals</option>
            <option value="neq">not equals</option>
            <option value="gt">greater than</option>
            <option value="lt">less than</option>
            <option value="contains">contains</option>
          </select>
          <input
            className="input"
            placeholder="Value"
            value={String(f.value ?? "")}
            onChange={(e) => update(i, { value: e.target.value })}
          />
          <button type="button" className="btn btn-danger btn-sm" onClick={() => remove(i)}>
            ×
          </button>
        </div>
      ))}
    </div>
  );
}
