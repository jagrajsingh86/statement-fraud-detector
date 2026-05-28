import { NavLink, Route, Routes, Navigate } from 'react-router-dom'
import ScanPage from './pages/ScanPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'

export default function App() {
  return (
    <div className="flex h-screen">
      <aside className="w-60 bg-navy text-white flex flex-col">
        <div className="px-6 py-5 border-b border-navy-light">
          <div className="text-xs uppercase tracking-wider text-slate-400">Finance · Fraud</div>
          <div className="text-lg font-semibold mt-1">Statement Detector</div>
        </div>
        <nav className="flex flex-col py-4">
          <NavItem to="/scan" label="Scan" />
          <NavItem to="/history" label="History" />
        </nav>
        <div className="mt-auto px-6 py-4 text-xs text-slate-400">v0.1 MVP</div>
      </aside>
      <main className="flex-1 overflow-y-auto p-8">
        <Routes>
          <Route path="/" element={<Navigate to="/scan" replace />} />
          <Route path="/scan" element={<ScanPage />} />
          <Route path="/history" element={<HistoryPage />} />
        </Routes>
      </main>
    </div>
  )
}

function NavItem({ to, label }) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        `px-6 py-2.5 text-sm font-medium ${isActive ? 'bg-navy-light text-white' : 'text-slate-300 hover:bg-navy-light'}`
      }
    >
      {label}
    </NavLink>
  )
}
