import { useEffect, useState } from 'react'
import HistoryTable from '../components/HistoryTable.jsx'
import FindingsPanel from '../components/FindingsPanel.jsx'
import RiskScoreCard from '../components/RiskScoreCard.jsx'
import { fetchHistory, fetchAnalysis, deleteAnalysis } from '../api.js'

export default function HistoryPage() {
  const [rows, setRows] = useState([])
  const [filter, setFilter] = useState({ minScore: 0, q: '' })
  const [selected, setSelected] = useState(null)

  const load = () => fetchHistory().then(setRows).catch(console.error)
  useEffect(() => { load() }, [])

  const view = async (id) => setSelected(await fetchAnalysis(id))
  const del = async (id) => {
    if (!confirm('Delete this analysis?')) return
    await deleteAnalysis(id); load()
    if (selected?.analysis_id === id) setSelected(null)
  }

  const visible = rows.filter(r =>
    r.risk_score >= filter.minScore &&
    (!filter.q || `${r.student_name} ${r.student_id} ${r.filename}`.toLowerCase().includes(filter.q.toLowerCase()))
  )

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header>
        <h1 className="text-2xl font-bold text-navy">Scan History</h1>
        <p className="text-sm text-slate-600">All prior analyses. Used for cross-applicant fingerprint matching.</p>
      </header>

      <div className="flex gap-4 items-center bg-white rounded-lg shadow-sm p-4">
        <label className="text-sm flex-1">
          <span className="text-xs uppercase text-slate-500 block mb-1">Search</span>
          <input value={filter.q} onChange={e => setFilter({ ...filter, q: e.target.value })}
                 placeholder="Name, ID, or filename"
                 className="w-full px-3 py-2 border border-slate-300 rounded-md" />
        </label>
        <label className="text-sm w-64">
          <span className="text-xs uppercase text-slate-500 block mb-1">Min risk score: {filter.minScore}</span>
          <input type="range" min="0" max="100" value={filter.minScore}
                 onChange={e => setFilter({ ...filter, minScore: Number(e.target.value) })}
                 className="w-full" />
        </label>
      </div>

      <HistoryTable rows={visible} onView={view} onDelete={del} />

      {selected && (
        <div className="bg-white rounded-lg shadow-sm p-6 space-y-4">
          <div className="flex justify-between items-start">
            <div>
              <h2 className="text-lg font-bold text-navy">{selected.filename}</h2>
              <div className="text-xs text-slate-500">{selected.student_name} · {selected.created_at?.slice(0, 19)}</div>
            </div>
            <button onClick={() => setSelected(null)} className="text-slate-500">✕</button>
          </div>
          <div className="grid grid-cols-3 gap-4">
            <RiskScoreCard score={selected.risk_score} level={selected.risk_level} />
            <div className="col-span-2">
              <FindingsPanel checks={selected.checks} />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
