import { RadialBarChart, RadialBar, PolarAngleAxis, ResponsiveContainer } from 'recharts'

const COLORS = { LOW: '#16a34a', MEDIUM: '#f59e0b', HIGH: '#ea580c', CRITICAL: '#dc2626' }

export default function RiskScoreCard({ score, level }) {
  const color = COLORS[level] || '#64748b'
  const data = [{ name: 'risk', value: score, fill: color }]
  return (
    <div className="bg-white rounded-lg shadow-sm p-6 flex flex-col items-center">
      <div className="text-xs uppercase tracking-wider text-slate-500">Composite Risk Score</div>
      <div className="w-48 h-48 relative">
        <ResponsiveContainer>
          <RadialBarChart innerRadius="75%" outerRadius="100%" data={data} startAngle={90} endAngle={-270}>
            <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
            <RadialBar dataKey="value" cornerRadius={10} background={{ fill: '#e2e8f0' }} />
          </RadialBarChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <div className="text-4xl font-bold" style={{ color }}>{score?.toFixed?.(0) ?? score}</div>
          <div className="text-xs uppercase tracking-wider mt-1" style={{ color }}>{level}</div>
        </div>
      </div>
    </div>
  )
}
