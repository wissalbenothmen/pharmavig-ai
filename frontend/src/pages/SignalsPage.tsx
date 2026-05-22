import { useEffect, useState } from 'react'
import api from '../api/client'
import type { SignalAlert } from '../api/types'
import { useAuthStore } from '../store/authStore'
import { RefreshCw, AlertTriangle, Search, BrainCircuit, TrendingUp, Sparkles } from 'lucide-react'
import { Card, CardHeader, CardBody, Badge, AiChip, Sparkline, EmptyState, useToast } from '../components/ui'

const STAFF_ROLES = ['pv_officer', 'safety_scientist', 'regulatory_affairs', 'medical_monitor', 'qppv', 'db_manager', 'it_admin']

const statusTone: Record<string, 'danger' | 'warning' | 'info' | 'success' | 'muted'> = {
  open: 'danger',
  under_review: 'warning',
  validated: 'info',
  refuted: 'success',
  closed: 'muted',
}

interface TrendPoint { week: number; label: string; prr: number; threshold_breached: boolean }

export default function SignalsPage() {
  const { user } = useAuthStore()
  const { push } = useToast()
  const [alerts, setAlerts] = useState<SignalAlert[]>([])
  const [trends, setTrends] = useState<Record<string, number[]>>({})
  const [loading, setLoading] = useState(true)
  const [computing, setComputing] = useState(false)
  const [statusFilter, setStatusFilter] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedAlert, setSelectedAlert] = useState<SignalAlert | null>(null)
  const [newStatus, setNewStatus] = useState('')
  const [rationale, setRationale] = useState('')

  const fetchAlerts = async () => {
    const params = statusFilter ? `?status=${statusFilter}` : ''
    const r = await api.get<SignalAlert[]>(`/signals/alerts${params}`)
    setAlerts(r.data)
    setLoading(false)
    // Load trends in parallel
    const entries: Array<[string, number[]]> = await Promise.all(
      r.data.slice(0, 20).map(async (a): Promise<[string, number[]]> => {
        try {
          const t = await api.get<{ series: TrendPoint[] }>(`/analytics/signal-trend/${a.id}?weeks=10`)
          return [a.id, t.data.series.map((p) => p.prr)]
        } catch {
          return [a.id, [] as number[]]
        }
      }),
    )
    const next: Record<string, number[]> = {}
    entries.forEach(([k, v]) => { next[k] = v })
    setTrends(next)
  }

  useEffect(() => { fetchAlerts() }, [statusFilter])

  const handleCompute = async () => {
    setComputing(true)
    try {
      const r = await api.post('/signals/compute-metrics')
      await fetchAlerts()
      push(`AI signal scan complete — ${r.data.alerts_created} new alert(s) detected`, 'success')
    } catch {
      push('Failed to compute metrics', 'error')
    } finally {
      setComputing(false)
    }
  }

  const handleUpdateStatus = async () => {
    if (!selectedAlert || !newStatus) return
    await api.patch(`/signals/alerts/${selectedAlert.id}/status`, { status: newStatus, reason: rationale })
    push(`Signal status updated to "${newStatus.replace('_', ' ')}"`, 'success')
    setSelectedAlert(null)
    setRationale('')
    fetchAlerts()
  }

  const visibleAlerts = alerts.filter((a) => {
    if (!searchQuery) return true
    const q = searchQuery.toLowerCase()
    const name = (a.product_name || a.product_id).toLowerCase()
    return name.includes(q) || (a.pt_text || '').toLowerCase().includes(q) || (a.pt_code || '').toLowerCase().includes(q)
  })

  return (
    <div className="p-8 max-w-[1600px] mx-auto">
      <div className="flex items-end justify-between flex-wrap gap-4 mb-6">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="chip-ai"><Sparkles className="w-3 h-3" /> PRR/ROR AI signal scanner</span>
            <Badge tone="info">Disproportionality</Badge>
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white">Safety <span className="gradient-text">Signals</span></h1>
          <p className="text-pharma-300 text-sm mt-1.5">
            Threshold: PRR ≥ 2.0 · N ≥ 3 · χ² ≥ 4.0 — auto-validated against MedDRA SOC hierarchy.
          </p>
        </div>
        {user && STAFF_ROLES.includes(user.role) && (
          <button
            onClick={handleCompute}
            disabled={computing}
            className="btn-primary disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${computing ? 'animate-spin' : ''}`} />
            {computing ? 'Computing…' : 'Compute Signals'}
          </button>
        )}
      </div>

      {/* Search + Filter */}
      <div className="flex flex-wrap gap-3 mb-6">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-pharma-400 pointer-events-none" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by product or PT term…"
            className="w-full bg-pharma-900/80 border border-pharma-700 text-sm text-white placeholder-pharma-400 rounded-xl pl-9 pr-4 py-2.5 focus:outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/30"
          />
        </div>
        <select
          onChange={(e) => setStatusFilter(e.target.value)}
          className="bg-pharma-900/80 border border-pharma-700 text-sm text-pharma-100 rounded-xl px-3 py-2.5 focus:outline-none"
        >
          <option value="">All Status</option>
          {['open', 'under_review', 'validated', 'refuted', 'closed'].map((s) => (
            <option key={s} value={s}>{s.replace('_', ' ')}</option>
          ))}
        </select>
      </div>

      {/* Stats strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
        {[
          { label: 'Total alerts', value: alerts.length, tone: 'info' as const, icon: AlertTriangle },
          { label: 'Open', value: alerts.filter(a => a.status === 'open').length, tone: 'danger' as const, icon: AlertTriangle },
          { label: 'Validated', value: alerts.filter(a => a.status === 'validated').length, tone: 'warning' as const, icon: TrendingUp },
          { label: 'Avg PRR', value: alerts.length ? (alerts.reduce((s, a) => s + (a.prr || 0), 0) / alerts.length).toFixed(2) : '—', tone: 'brand' as const, icon: BrainCircuit },
        ].map((s) => (
          <Card key={s.label} accent={s.tone === 'danger' ? 'danger' : s.tone === 'warning' ? 'warning' : s.tone === 'info' ? 'sky' : 'brand'}>
            <div className="p-4 flex items-center justify-between">
              <div>
                <div className="text-[10px] uppercase tracking-wider text-pharma-300 font-semibold">{s.label}</div>
                <div className="text-2xl font-extrabold text-white tabular-nums mt-1">{s.value}</div>
              </div>
              <s.icon className="w-5 h-5 text-pharma-300" />
            </div>
          </Card>
        ))}
      </div>

      <Card>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-pharma-800">
                {['Product', 'PT Term', 'PRR Trend', 'PRR', 'ROR', 'N', 'Detected', 'Status', 'AI', ''].map((h) => (
                  <th key={h} className="text-left px-4 py-3 text-[10px] font-semibold text-pharma-300 uppercase tracking-wider">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-pharma-800/80">
              {loading ? (
                <tr><td colSpan={10} className="px-4 py-12 text-center text-pharma-300">Scanning signal universe…</td></tr>
              ) : visibleAlerts.length === 0 ? (
                <tr><td colSpan={10}><EmptyState icon={<AlertTriangle className="w-5 h-5" />} title="No signals match" description={alerts.length ? 'Try a broader search.' : 'Click Compute Signals after adding cases with codings.'} /></td></tr>
              ) : (
                visibleAlerts.map((a) => {
                  const thresholdMet = (a.prr ?? 0) >= 2.0
                  const trend = trends[a.id] || []
                  const displayName = a.product_name && a.product_name.trim() ? a.product_name : `Product ${a.product_id.slice(0, 6)}…`
                  return (
                    <tr key={a.id} className={`hover:bg-pharma-800/40 transition-colors ${thresholdMet ? 'bg-red-950/10' : ''}`}>
                      <td className="px-4 py-3 text-sm font-medium text-white">{displayName}</td>
                      <td className="px-4 py-3">
                        <div className="text-sm font-semibold text-white">{a.pt_text}</div>
                        <div className="text-[10px] font-mono text-pharma-300">PT {a.pt_code}</div>
                      </td>
                      <td className="px-4 py-3">
                        {trend.length > 1 ? (
                          <Sparkline data={trend} width={92} height={28} stroke={thresholdMet ? '#ef4444' : '#38bdf8'} />
                        ) : (
                          <span className="text-xs text-pharma-400">—</span>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <span className={`text-sm font-extrabold tabular-nums ${thresholdMet ? 'text-red-300' : 'text-pharma-200'}`}>
                          {a.prr?.toFixed(2) ?? '—'}
                        </span>
                        {thresholdMet && <div className="text-[9px] text-red-400 font-semibold">≥ THRESHOLD</div>}
                      </td>
                      <td className="px-4 py-3 text-sm text-pharma-100 tabular-nums">{a.ror?.toFixed(2) ?? '—'}</td>
                      <td className="px-4 py-3 text-sm text-white font-semibold tabular-nums">{a.n}</td>
                      <td className="px-4 py-3 text-xs text-pharma-300">{new Date(a.first_detected).toLocaleDateString()}</td>
                      <td className="px-4 py-3">
                        <Badge tone={statusTone[a.status] || 'muted'}>{a.status.replace('_', ' ')}</Badge>
                      </td>
                      <td className="px-4 py-3"><AiChip /></td>
                      <td className="px-4 py-3 text-right">
                        {user && STAFF_ROLES.includes(user.role) && (
                          <button
                            onClick={() => { setSelectedAlert(a); setNewStatus(a.status) }}
                            className="text-[11px] text-brand-300 hover:text-brand-200 border border-brand-700/60 hover:border-brand-600 px-2 py-1 rounded-lg transition-colors"
                          >
                            Update
                          </button>
                        )}
                      </td>
                    </tr>
                  )
                })
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Update Modal */}
      {selectedAlert && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 p-4 animate-fade-in-up">
          <div className="card-raised p-6 w-full max-w-md">
            <div className="flex items-center gap-2 mb-3">
              <BrainCircuit className="w-4 h-4 text-brand-400" />
              <h2 className="text-lg font-bold text-white">Update Signal Status</h2>
            </div>
            <div className="bg-pharma-950/60 border border-pharma-800 rounded-xl p-3 mb-4 text-xs text-pharma-200 space-y-1">
              <div><span className="text-pharma-400">Product:</span> {selectedAlert.product_name || `Product ${selectedAlert.product_id.slice(0, 8)}…`}</div>
              <div><span className="text-pharma-400">PT Term:</span> {selectedAlert.pt_text} ({selectedAlert.pt_code})</div>
              <div><span className="text-pharma-400">Current:</span> <Badge tone="warning">{selectedAlert.status.replace('_', ' ')}</Badge> → <Badge tone="brand">{newStatus.replace('_', ' ')}</Badge></div>
              <div><span className="text-pharma-400">PRR:</span> {selectedAlert.prr?.toFixed(2)} · <span className="text-pharma-400">N:</span> {selectedAlert.n}</div>
            </div>
            <div className="mb-4">
              <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">New status</label>
              <select
                value={newStatus}
                onChange={(e) => setNewStatus(e.target.value)}
                className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-brand-500"
              >
                {['open', 'under_review', 'validated', 'refuted', 'closed'].map((s) => (
                  <option key={s} value={s}>{s.replace('_', ' ')}</option>
                ))}
              </select>
            </div>
            <div className="mb-4">
              <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Rationale (required)</label>
              <textarea
                value={rationale}
                onChange={(e) => setRationale(e.target.value)}
                rows={3}
                placeholder="Clinical / epidemiological rationale — captured in audit log…"
                className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white placeholder-pharma-500 focus:outline-none focus:border-brand-500 resize-none"
              />
            </div>
            <div className="flex gap-3">
              <button onClick={() => { setSelectedAlert(null); setRationale('') }} className="flex-1 btn-ghost justify-center">Cancel</button>
              <button onClick={handleUpdateStatus} className="flex-1 btn-primary justify-center">Save</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
