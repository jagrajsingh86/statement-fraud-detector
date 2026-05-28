import { useState } from 'react'

const STATUS_STYLE = {
  pass: { bg: 'bg-green-100', text: 'text-green-800', icon: '✓' },
  warning: { bg: 'bg-amber-100', text: 'text-amber-800', icon: '⚠' },
  fail: { bg: 'bg-red-100', text: 'text-red-800', icon: '✗' },
  error: { bg: 'bg-slate-200', text: 'text-slate-700', icon: '!' },
  skipped: { bg: 'bg-slate-100', text: 'text-slate-500', icon: '–' },
}

export default function CheckResultCard({ check }) {
  const [open, setOpen] = useState(false)
  const s = STATUS_STYLE[check.status] || STATUS_STYLE.skipped
  return (
    <div className="bg-white rounded-lg shadow-sm p-4">
      <div className="flex items-start justify-between gap-2">
        <div className="font-medium text-sm text-navy flex-1">{check.check_name}</div>
        <span className={`px-2 py-0.5 text-xs font-semibold uppercase rounded ${s.bg} ${s.text}`}>
          {s.icon} {check.status}
        </span>
      </div>
      <div className="text-xs text-slate-600 mt-2 line-clamp-2">{check.summary}</div>
      {check.details?.length > 0 && (
        <button onClick={() => setOpen(!open)} className="text-xs text-navy mt-2 hover:underline">
          {open ? 'Hide' : 'Details'} ({check.details.length})
        </button>
      )}
      {open && (
        <ul className="mt-2 text-xs text-slate-700 space-y-1 list-disc list-inside">
          {check.details.map((d, i) => <li key={i}>{d}</li>)}
        </ul>
      )}
    </div>
  )
}
