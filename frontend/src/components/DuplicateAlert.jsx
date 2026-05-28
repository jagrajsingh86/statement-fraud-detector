export default function DuplicateAlert({ matches }) {
  if (!matches?.length) return null
  return (
    <div className="bg-red-50 border border-red-200 rounded-lg p-4">
      <div className="flex items-center gap-2 font-semibold text-red-800">
        ⚠ This document matches {matches.length} other submission{matches.length > 1 ? 's' : ''}
      </div>
      <ul className="mt-2 text-sm text-red-700 space-y-1">
        {matches.map((m, i) => (
          <li key={i}>
            <span className="font-mono text-xs bg-red-100 px-1.5 py-0.5 rounded">{m.match_type}</span>
            {' '}<strong>{m.student_name || '(unknown)'}</strong> · {m.filename} ·
            {' '}<span className="text-xs">{m.created_at?.slice(0, 10)}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}
