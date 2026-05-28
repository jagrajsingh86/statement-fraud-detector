export default function AnalysisProgress() {
  return (
    <div className="bg-white rounded-lg shadow-sm p-8 text-center space-y-4">
      <div className="text-navy font-semibold">Running fraud analysis…</div>
      <div className="text-xs text-slate-500">
        Extracting transactions, recalculating balances, fingerprinting document.
        This typically takes 15–30 seconds.
      </div>
      <div className="w-full h-1 bg-slate-100 rounded overflow-hidden">
        <div className="h-full bg-navy animate-pulse" style={{ width: '60%' }} />
      </div>
    </div>
  )
}
