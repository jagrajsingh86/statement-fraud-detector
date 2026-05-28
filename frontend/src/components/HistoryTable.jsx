const LEVEL_COLOR = {
  LOW: 'bg-green-100 text-green-800',
  MEDIUM: 'bg-amber-100 text-amber-800',
  HIGH: 'bg-orange-100 text-orange-800',
  CRITICAL: 'bg-red-100 text-red-800',
}

export default function HistoryTable({ rows, onDelete, onView }) {
  if (!rows?.length) {
    return <div className="bg-white rounded-lg shadow-sm p-8 text-center text-slate-500">No scans yet.</div>
  }
  return (
    <div className="bg-white rounded-lg shadow-sm overflow-hidden">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 text-slate-600 text-xs uppercase">
          <tr>
            <Th>Date</Th><Th>Student</Th><Th>ID</Th><Th>Filename</Th>
            <Th>Risk</Th><Th>Level</Th><Th>Actions</Th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {rows.map(r => (
            <tr key={r.analysis_id} className="hover:bg-slate-50">
              <Td>{r.created_at?.slice(0, 10)}</Td>
              <Td>{r.student_name || '—'}</Td>
              <Td>{r.student_id || '—'}</Td>
              <Td className="font-mono text-xs truncate max-w-xs">{r.filename}</Td>
              <Td>{r.risk_score.toFixed(0)}</Td>
              <Td>
                <span className={`px-2 py-0.5 rounded text-xs font-semibold ${LEVEL_COLOR[r.risk_level] || ''}`}>
                  {r.risk_level}
                </span>
              </Td>
              <Td>
                <button onClick={() => onView(r.analysis_id)} className="text-navy hover:underline mr-3">View</button>
                <button onClick={() => onDelete(r.analysis_id)} className="text-red-600 hover:underline">Delete</button>
              </Td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

const Th = ({ children }) => <th className="px-4 py-2 text-left font-semibold">{children}</th>
const Td = ({ children, className = '' }) => <td className={`px-4 py-2 ${className}`}>{children}</td>
