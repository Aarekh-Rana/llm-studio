export default function Field({ field, value, onChange }) {
  const id = `field-${field.name}`
  let input

  if (field.type === 'select') {
    input = (
      <select id={id} className="themed-input" value={value} onChange={(e) => onChange(field.options.find((o) => String(o.value) === e.target.value).value)}>
        {field.options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    )
  } else if (field.type === 'textarea') {
    input = (
      <textarea id={id} className="themed-input resize-y" rows={field.rows || 4} placeholder={field.placeholder} value={value} onChange={(e) => onChange(e.target.value)} />
    )
  } else {
    input = <input id={id} className="themed-input" placeholder={field.placeholder} value={value} onChange={(e) => onChange(e.target.value)} />
  }

  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-semibold" style={{ color: 'var(--muted)' }}>
        {field.label}
      </label>
      {input}
    </div>
  )
}
