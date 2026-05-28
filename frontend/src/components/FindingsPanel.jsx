import { useState } from 'react'

export default function FindingsPanel({ checks }) {
  const [openId, setOpenId] = useState(null)
  return (
    <div className="bg-white rounded-lg shadow-sm">
      <div className="px-4 py-3 border-b border-slate-200 font-semibold text-navy">Full findings</div>
      <div className="divide-y divide-slate-100">
        {checks.map(c => (
          <div key={c.check_id}>
            <button onClick={() => setOpenId(openId === c.check_id ? null : c.check_id)}
                    className="w-full px-4 py-3 flex justify-between items-center hover:bg-slate-50 text-left">
              <span className="text-sm font-medium">{c.check_name}</span>
              <span className="text-xs uppercase font-semibold text-slate-500">{c.status}</span>
            </button>
            {openId === c.check_id && (
              <div className="px-4 pb-4 text-xs text-slate-700 space-y-2">
                <div className="italic text-slate-600">{c.summary}</div>
                <ul className="list-disc list-inside space-y-0.5">
                  {(c.details || []).map((d, i) => <li key={i}>{d}</li>)}
                </ul>
                {c.evidence && (
                  <pre className="bg-slate-50 p-2 rounded overflow-x-auto text-[10px] leading-tight max-h-60">
                    {JSON.stringify(c.evidence, null, 2)}
                  </pre>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
