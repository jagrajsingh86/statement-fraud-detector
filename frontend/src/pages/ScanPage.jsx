import { useState } from 'react'
import UploadZone from '../components/UploadZone.jsx'
import AnalysisProgress from '../components/AnalysisProgress.jsx'
import RiskScoreCard from '../components/RiskScoreCard.jsx'
import CheckResultCard from '../components/CheckResultCard.jsx'
import DuplicateAlert from '../components/DuplicateAlert.jsx'
import FindingsPanel from '../components/FindingsPanel.jsx'
import { analyzeFile } from '../api.js'

export default function ScanPage() {
  const [state, setState] = useState('idle') // idle | analyzing | done | error
  const [report, setReport] = useState(null)
  const [error, setError] = useState(null)

  const onSubmit = async (file, meta) => {
    setState('analyzing'); setError(null); setReport(null)
    try {
      const r = await analyzeFile(file, meta)
      setReport(r); setState('done')
    } catch (e) {
      setError(e?.response?.data?.detail || e.message)
      setState('error')
    }
  }

  const reset = () => { setState('idle'); setReport(null); setError(null) }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header>
        <h1 className="text-2xl font-bold text-navy">Statement Analysis</h1>
        <p className="text-sm text-slate-600">Upload a bank statement PDF to run 11 fraud-detection checks.</p>
      </header>

      {state === 'idle' && <UploadZone onSubmit={onSubmit} />}
      {state === 'analyzing' && <AnalysisProgress />}
      {state === 'error' && (
        <div className="bg-red-50 border border-red-200 rounded p-4 text-red-800">
          <div className="font-semibold">Analysis failed</div>
          <div className="text-sm mt-1">{error}</div>
          <button onClick={reset} className="mt-3 px-3 py-1.5 bg-navy text-white text-sm rounded">Try again</button>
        </div>
      )}

      {state === 'done' && report && (
        <div className="space-y-6">
          <div className="grid grid-cols-3 gap-6">
            <RiskScoreCard score={report.risk_score} level={report.risk_level} />
            <div className="col-span-2 bg-white rounded-lg shadow-sm p-6">
              <div className="text-xs uppercase tracking-wider text-slate-500 mb-2">Document</div>
              <div className="grid grid-cols-2 gap-y-1 text-sm">
                <Field label="File">{report.filename}</Field>
                <Field label="Student">{report.student_name || '—'}</Field>
                <Field label="Bank">{report.extracted_data?.bank_name || report.claimed_bank || '—'}</Field>
                <Field label="Account holder">{report.extracted_data?.account_holder_name || '—'}</Field>
                <Field label="Period">
                  {report.extracted_data?.statement_period_start || '?'} → {report.extracted_data?.statement_period_end || '?'}
                </Field>
                <Field label="Pages / size">{report.page_count} · {(report.file_size_bytes / 1024 / 1024).toFixed(2)} MB</Field>
              </div>
              <div className="mt-3 text-xs text-slate-400">
                Processed in {report.processing_time_seconds}s
              </div>
            </div>
          </div>

          <DuplicateAlert matches={report.duplicate_matches} />

          <div className="grid grid-cols-3 gap-4">
            {report.checks.map(c => <CheckResultCard key={c.check_id} check={c} />)}
          </div>

          <FindingsPanel checks={report.checks} />

          <button onClick={reset} className="px-4 py-2 bg-navy text-white text-sm rounded">Scan another</button>
        </div>
      )}
    </div>
  )
}

function Field({ label, children }) {
  return (
    <div className="text-sm">
      <span className="text-slate-500 mr-2">{label}:</span>
      <span className="text-navy">{children}</span>
    </div>
  )
}
