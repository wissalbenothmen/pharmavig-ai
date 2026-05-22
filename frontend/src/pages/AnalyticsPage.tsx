import { useEffect, useState } from 'react'
import api from '../api/client'
import type { AnalyticsOverview } from '../api/types'
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, Legend,
} from 'recharts'

const COLORS = ['#14b8a6', '#0ea5e9', '#8b5cf6', '#f59e0b', '#ef4444', '#06b6d4']

function toChartData(record: Record<string, number>) {
  return Object.entries(record).map(([name, value]) => ({ name: name.replace(/_/g, ' '), value }))
}

export default function AnalyticsPage() {
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get<AnalyticsOverview>('/analytics/overview').then((r) => {
      setOverview(r.data)
      setLoading(false)
    })
  }, [])

  if (loading) return <div className="p-8 text-pharma-400">Loading analytics...</div>
  if (!overview) return null

  const sourcePieData = toChartData(overview.cases_by_source)
  const statusBarData = toChartData(overview.cases_by_status)
  const signalPieData = toChartData(overview.signals_by_status)

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-white">Analytics</h1>
        <p className="text-pharma-400 text-sm">Pharmacovigilance KPIs and signal overview</p>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Total Cases', value: overview.total_cases, color: 'text-teal-400' },
          { label: 'Open Signals', value: overview.open_signals, color: 'text-red-400' },
          { label: 'Literature Pending', value: overview.literature_pending, color: 'text-yellow-400' },
          { label: 'Compliance Rate', value: `${overview.submission_compliance_rate}%`, color: 'text-green-400' },
        ].map((k) => (
          <div key={k.label} className="bg-pharma-900 border border-pharma-800 rounded-xl p-5">
            <div className="text-xs text-pharma-400 mb-2">{k.label}</div>
            <div className={`text-3xl font-bold ${k.color}`}>{k.value}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Cases by Source (Pie) */}
        <div className="bg-pharma-900 border border-pharma-800 rounded-xl p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Cases by Source Type</h3>
          {sourcePieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie
                  data={sourcePieData}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  dataKey="value"
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  labelLine={false}
                >
                  {sourcePieData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#082f49', border: '1px solid #075985', color: '#e2e8f0' }} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-pharma-500 text-sm text-center py-12">No data yet</p>
          )}
        </div>

        {/* Cases by Status (Bar) */}
        <div className="bg-pharma-900 border border-pharma-800 rounded-xl p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Cases by Status</h3>
          {statusBarData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={statusBarData}>
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip contentStyle={{ backgroundColor: '#082f49', border: '1px solid #075985', color: '#e2e8f0' }} />
                <Bar dataKey="value" fill="#14b8a6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-pharma-500 text-sm text-center py-12">No data yet</p>
          )}
        </div>

        {/* Signal Alerts by Status (Pie) */}
        <div className="bg-pharma-900 border border-pharma-800 rounded-xl p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Signal Alerts by Status</h3>
          {signalPieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie
                  data={signalPieData}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  dataKey="value"
                >
                  {signalPieData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#082f49', border: '1px solid #075985', color: '#e2e8f0' }} />
                <Legend formatter={(value) => <span style={{ color: '#94a3b8', fontSize: 11 }}>{value}</span>} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-pharma-500 text-sm text-center py-12">No signal alerts yet</p>
          )}
        </div>

        {/* Submission Compliance */}
        <div className="bg-pharma-900 border border-pharma-800 rounded-xl p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Submission Compliance</h3>
          <div className="flex items-center justify-center h-40">
            <div className="text-center">
              <div className="text-5xl font-bold text-teal-400 mb-2">{overview.submission_compliance_rate}%</div>
              <p className="text-pharma-400 text-sm">submissions on-time</p>
              <div className="mt-4 h-3 bg-pharma-800 rounded-full w-48 mx-auto">
                <div
                  className="h-3 bg-teal-500 rounded-full transition-all"
                  style={{ width: `${overview.submission_compliance_rate}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
