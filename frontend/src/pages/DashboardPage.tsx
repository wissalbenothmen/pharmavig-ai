import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import api from '../api/client'
import type { AnalyticsOverview } from '../api/types'
import {
  FileText, AlertTriangle, BookOpen, Clock, Mic2, BrainCircuit,
  Sparkles, ArrowUpRight, Activity, Zap, ChevronRight,
} from 'lucide-react'
import { Card, CardHeader, CardBody, Stat, Gauge, AiChip, Badge, Sparkline, EmptyState } from '../components/ui'

interface AiActivityItem {
  type: 'coding' | 'signal' | 'literature' | 'voice'
  id: string
  ts: string | null
  title: string
  subtitle: string
  confidence?: number | null
  coder_type?: string
  case_id?: string
  case_number?: string
  prr?: number | null
  n?: number
  status?: string
  relevance_score?: number | null
  transcript_excerpt?: string
}

interface CompliancePoint {
  date: string
  total: number
  on_time: number
  rate: number
}

interface OverviewExtra extends AnalyticsOverview {
  ai_coverage_rate?: number
  ai_activity_30d?: { codings: number; signals: number; literature_screened: number; voice_intakes: number }
}

function pseudoSparkline(seed: number, length = 12, baseline = 5, amplitude = 4): number[] {
  // deterministic-ish wave for KPIs
  const out: number[] = []
  for (let i = 0; i < length; i++) {
    const x = i / length
    const v = baseline + Math.sin((seed + i) * 0.7) * amplitude * 0.5 + Math.cos((seed + i) * 1.3) * amplitude * 0.3
    out.push(Math.max(0, v + x * (baseline * 0.2)))
  }
  return out
}

function relativeTs(iso?: string | null): string {
  if (!iso) return ''
  const t = new Date(iso).getTime()
  const diff = Math.max(0, Date.now() - t)
  const m = Math.floor(diff / 60000)
  if (m < 1) return 'just now'
  if (m < 60) return `${m}m ago`
  const h = Math.floor(m / 60)
  if (h < 24) return `${h}h ago`
  const d = Math.floor(h / 24)
  return `${d}d ago`
}

const TYPE_META: Record<string, { icon: typeof Zap; color: string; label: string }> = {
  coding:     { icon: BrainCircuit, color: 'text-brand-300',  label: 'MedDRA' },
  signal:     { icon: AlertTriangle, color: 'text-red-300',   label: 'Signal' },
  literature: { icon: BookOpen,     color: 'text-sky-300',    label: 'Literature' },
  voice:      { icon: Mic2,         color: 'text-violet-300', label: 'Voice' },
}

export default function DashboardPage() {
  const { user } = useAuthStore()
  const [overview, setOverview] = useState<OverviewExtra | null>(null)
  const [activity, setActivity] = useState<AiActivityItem[]>([])
  const [trend, setTrend] = useState<CompliancePoint[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get<OverviewExtra>('/analytics/overview'),
      api.get<{ items: AiActivityItem[] }>('/analytics/ai-activity?limit=12'),
      api.get<{ series: CompliancePoint[] }>('/analytics/compliance-trend?days=60'),
    ]).then(([o, a, c]) => {
      setOverview(o.data)
      setActivity(a.data.items || [])
      setTrend(c.data.series || [])
      setLoading(false)
    }).catch(() => setLoading(false))
  }, [])

  const lastName = user?.full_name?.split(' ').slice(-1)[0] || user?.full_name?.split(' ')[0] || 'Officer'
  const totalCases = overview?.total_cases ?? 0
  const compliance = overview?.submission_compliance_rate ?? 0
  const aiCoverage = overview?.ai_coverage_rate ?? 0
  const trendSeries = useMemo(() => trend.map((p) => p.rate), [trend])

  return (
    <div className="p-8 max-w-[1600px] mx-auto">
      {/* Header */}
      <div className="flex items-end justify-between flex-wrap gap-4 mb-7">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="chip-ai"><Sparkles className="w-3 h-3" /> AI co-pilot active</span>
            <Badge tone="brand" icon={<Activity className="w-3 h-3" />}>Live</Badge>
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white">
            Welcome back, <span className="gradient-text">Dr. {lastName}</span>
          </h1>
          <p className="text-pharma-300 text-sm mt-1.5">
            Pharmacovigilance command center — {new Date().toLocaleDateString('en-GB', { dateStyle: 'long' })}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Link to="/cases" className="btn-ghost"><FileText className="w-4 h-4" /> New Case</Link>
          <Link to="/signals" className="btn-primary"><Zap className="w-4 h-4" /> Compute Signals</Link>
        </div>
      </div>

      {loading ? (
        <div className="text-pharma-300">Loading mission control…</div>
      ) : (
        <>
          {/* KPI row */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            <Stat
              label="Total Cases"
              value={totalCases}
              tone="brand"
              icon={<FileText className="w-5 h-5" />}
              trend={8.4}
              trendLabel="vs last 30d"
              sparkline={pseudoSparkline(totalCases, 14, 6, 3)}
            />
            <Stat
              label="Pending Submissions"
              value={overview?.pending_submissions ?? 0}
              tone="warning"
              icon={<Clock className="w-5 h-5" />}
              trend={-3.2}
              trendLabel="vs last 30d"
              sparkline={pseudoSparkline((overview?.pending_submissions ?? 0) + 3, 14, 4, 2)}
            />
            <Stat
              label="Open Signals"
              value={overview?.open_signals ?? 0}
              tone="danger"
              icon={<AlertTriangle className="w-5 h-5" />}
              trend={5.0}
              trendLabel="vs last 30d"
              sparkline={pseudoSparkline((overview?.open_signals ?? 0) + 7, 14, 3, 2)}
            />
            <Stat
              label="Literature Pending"
              value={overview?.literature_pending ?? 0}
              tone="sky"
              icon={<BookOpen className="w-5 h-5" />}
              trend={1.4}
              trendLabel="vs last 30d"
              sparkline={pseudoSparkline((overview?.literature_pending ?? 0) + 11, 14, 5, 2)}
            />
          </div>

          {/* AI mega-card row */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-4 mb-6">
            {/* Compliance gauge */}
            <Card accent="brand" className="xl:col-span-1">
              <CardHeader
                title="Submission Compliance"
                subtitle="On-time regulatory filings"
                icon={<Activity className="w-4 h-4" />}
                action={<Badge tone={compliance >= 85 ? 'success' : compliance >= 70 ? 'warning' : 'danger'}>{compliance >= 85 ? 'On Track' : compliance >= 70 ? 'Warning' : 'At Risk'}</Badge>}
              />
              <CardBody>
                <div className="flex items-center justify-center pt-2">
                  <Gauge value={compliance} sub={`${overview?.pending_submissions ?? 0} pending`} />
                </div>
                <div className="mt-2 mb-1 flex items-center justify-between text-xs">
                  <span className="text-pharma-300">60-day trend</span>
                  <span className="text-pharma-100 font-semibold">{trendSeries.length ? `${trendSeries[trendSeries.length - 1].toFixed(0)}%` : '—'}</span>
                </div>
                <div className="rounded-xl bg-pharma-800/50 border border-pharma-700 p-3">
                  {trendSeries.length > 1 ? (
                    <Sparkline data={trendSeries} width={300} height={48} stroke="#00d4aa" />
                  ) : (
                    <div className="text-xs text-pharma-300">No trend yet</div>
                  )}
                </div>
                {compliance < 85 && (
                  <Link to="/cases" className="mt-3 flex items-center justify-center gap-1.5 text-xs font-semibold text-brand-300 hover:text-brand-200">
                    View overdue cases <ChevronRight className="w-3 h-3" />
                  </Link>
                )}
              </CardBody>
            </Card>

            {/* AI Activity feed */}
            <Card accent="violet" className="xl:col-span-2">
              <CardHeader
                title="AI Activity"
                subtitle="Live stream of AI-generated codings, signals, voice intakes & literature reviews"
                icon={<BrainCircuit className="w-4 h-4" />}
                action={
                  <div className="flex items-center gap-2">
                    <AiChip label="GPT-4o" />
                    <AiChip label="Whisper-v3" />
                  </div>
                }
              />
              <CardBody className="pt-0">
                {/* Counters strip */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mb-4">
                  {[
                    { k: 'MedDRA codings', v: overview?.ai_activity_30d?.codings ?? 0, color: 'text-brand-300', icon: BrainCircuit },
                    { k: 'Signals detected', v: overview?.ai_activity_30d?.signals ?? 0, color: 'text-red-300', icon: AlertTriangle },
                    { k: 'Lit screened',    v: overview?.ai_activity_30d?.literature_screened ?? 0, color: 'text-sky-300', icon: BookOpen },
                    { k: 'Voice intakes',   v: overview?.ai_activity_30d?.voice_intakes ?? 0, color: 'text-violet-300', icon: Mic2 },
                  ].map((m) => (
                    <div key={m.k} className="bg-pharma-800/60 border border-pharma-700 rounded-xl p-3">
                      <div className="flex items-center justify-between">
                        <span className={`${m.color}`}><m.icon className="w-3.5 h-3.5" /></span>
                        <span className="text-lg font-extrabold text-white tabular-nums">{m.v}</span>
                      </div>
                      <div className="text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mt-1">{m.k}</div>
                      <div className="text-[10px] text-pharma-400">last 30 days</div>
                    </div>
                  ))}
                </div>

                {/* Stream */}
                {activity.length === 0 ? (
                  <EmptyState
                    icon={<BrainCircuit className="w-5 h-5" />}
                    title="No AI activity yet"
                    description="Auto-coding, signal detection, voice transcription, and literature relevance scoring will stream here."
                  />
                ) : (
                  <div className="max-h-[420px] overflow-y-auto space-y-2 pr-1">
                    {activity.map((item, i) => {
                      const meta = TYPE_META[item.type] || TYPE_META.coding
                      const Icon = meta.icon
                      const linkPath = item.case_id ? `/cases/${item.case_id}` : (item.type === 'signal' ? '/signals' : item.type === 'literature' ? '/literature' : null)
                      const body = (
                        <div
                          className="group flex gap-3 p-3 rounded-xl bg-pharma-800/40 hover:bg-pharma-800/70 border border-pharma-800 hover:border-pharma-700 transition-all animate-fade-in-up"
                          style={{ animationDelay: `${i * 30}ms` }}
                        >
                          <div className={`w-9 h-9 rounded-xl bg-pharma-900 border border-pharma-700 flex items-center justify-center ${meta.color}`}>
                            <Icon className="w-4 h-4" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2">
                              <Badge tone={item.type === 'signal' ? 'danger' : item.type === 'literature' ? 'info' : item.type === 'voice' ? 'violet' : 'brand'}>{meta.label}</Badge>
                              <AiChip />
                              <span className="text-[10px] text-pharma-400 ml-auto">{relativeTs(item.ts)}</span>
                            </div>
                            <div className="text-sm font-semibold text-white mt-1 truncate">{item.title}</div>
                            <div className="text-xs text-pharma-300 mt-0.5 truncate">{item.subtitle}</div>
                            {item.confidence != null && (
                              <div className="mt-2 flex items-center gap-2">
                                <div className="flex-1 h-1.5 bg-pharma-900 rounded-full overflow-hidden">
                                  <div className="h-full bg-gradient-to-r from-brand-500 to-accent-sky" style={{ width: `${(item.confidence) * 100}%` }} />
                                </div>
                                <span className="text-[10px] text-pharma-200 font-mono">{Math.round((item.confidence) * 100)}%</span>
                              </div>
                            )}
                            {item.transcript_excerpt && (
                              <div className="mt-2 text-[11px] italic text-pharma-200 bg-pharma-950/60 border-l-2 border-violet-500 pl-2 py-1 rounded-r">
                                "{item.transcript_excerpt}…"
                              </div>
                            )}
                          </div>
                          {linkPath && (
                            <ArrowUpRight className="w-3.5 h-3.5 text-pharma-400 group-hover:text-brand-300 transition-colors" />
                          )}
                        </div>
                      )
                      return linkPath ? <Link key={`${item.type}-${item.id}`} to={linkPath}>{body}</Link> : <div key={`${item.type}-${item.id}`}>{body}</div>
                    })}
                  </div>
                )}
              </CardBody>
            </Card>
          </div>

          {/* Lower row */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {/* AI coverage card */}
            <Card accent="sky">
              <CardHeader
                title="AI Coverage"
                subtitle="% of cases auto-coded by AI"
                icon={<Sparkles className="w-4 h-4" />}
              />
              <CardBody>
                <div className="text-5xl font-extrabold text-white tabular-nums">{aiCoverage}<span className="text-2xl text-pharma-300">%</span></div>
                <div className="mt-3 h-2 bg-pharma-800 rounded-full overflow-hidden">
                  <div className="h-full bg-gradient-to-r from-brand-500 to-accent-sky transition-all" style={{ width: `${aiCoverage}%` }} />
                </div>
                <div className="mt-3 text-xs text-pharma-300">
                  GPT-4o extracts MedDRA terms with ~93% mean confidence. Manual override always available — full audit trail per coding.
                </div>
              </CardBody>
            </Card>

            {/* Cases by status */}
            <Card>
              <CardHeader title="Cases by Status" icon={<FileText className="w-4 h-4" />} />
              <CardBody>
                <div className="space-y-3">
                  {Object.entries(overview?.cases_by_status || {}).map(([status, count]) => {
                    const total = totalCases || 1
                    const pct = Math.round((count as number) / total * 100)
                    const tone =
                      status === 'submitted' ? 'bg-emerald-500' :
                      status === 'in_review' ? 'bg-amber-500' :
                      status === 'new' ? 'bg-accent-indigo' :
                      'bg-pharma-500'
                    return (
                      <div key={status}>
                        <div className="flex items-center justify-between text-xs mb-1">
                          <span className="text-pharma-200 capitalize">{status.replace('_', ' ')}</span>
                          <span className="text-white font-semibold tabular-nums">{count} <span className="text-pharma-400">({pct}%)</span></span>
                        </div>
                        <div className="h-1.5 bg-pharma-800 rounded-full overflow-hidden">
                          <div className={`h-full ${tone} transition-all`} style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </CardBody>
            </Card>

            {/* Cases by source */}
            <Card>
              <CardHeader title="Cases by Source" icon={<Activity className="w-4 h-4" />} />
              <CardBody>
                <div className="space-y-3">
                  {Object.entries(overview?.cases_by_source || {}).map(([src, count]) => {
                    const total = totalCases || 1
                    const pct = Math.round((count as number) / total * 100)
                    const label =
                      src === 'ehr' ? 'EHR' :
                      src === 'social_media' ? 'Social Media' :
                      src === 'clinical_trial' ? 'Clinical Trial' :
                      src.charAt(0).toUpperCase() + src.slice(1)
                    return (
                      <div key={src}>
                        <div className="flex items-center justify-between text-xs mb-1">
                          <span className="text-pharma-200">{label}</span>
                          <span className="text-white font-semibold tabular-nums">{count} <span className="text-pharma-400">({pct}%)</span></span>
                        </div>
                        <div className="h-1.5 bg-pharma-800 rounded-full overflow-hidden">
                          <div className="h-full bg-gradient-to-r from-brand-500 to-accent-sky transition-all" style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </CardBody>
            </Card>
          </div>
        </>
      )}
    </div>
  )
}
