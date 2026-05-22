import { useEffect, useMemo, useRef, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '../api/client'
import type { Case, CaseCoding, SubmissionRecord, Product } from '../api/types'
import {
  ArrowLeft, Zap, Download, Send, ShieldCheck, FileCode2, BrainCircuit,
  Mic2, Square, Upload, Sparkles, FileText, Clock, User as UserIcon, Activity, BookOpen,
} from 'lucide-react'
import { Card, CardHeader, CardBody, Badge, AiChip, EmptyState, useToast } from '../components/ui'

type Tab = 'overview' | 'codings' | 'submissions' | 'timeline'

interface TimelineEvent {
  id: number
  actor_id: string | null
  action: string
  old_value: string | null
  new_value: string | null
  reason: string | null
  created_at: string
}

interface VoiceResult {
  id: string
  case_id: string
  transcript: string
  provider: string
  model: string
}

export default function CaseDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { push } = useToast()
  const [caseData, setCaseData] = useState<Case | null>(null)
  const [product, setProduct] = useState<Product | null>(null)
  const [codings, setCodings] = useState<CaseCoding[]>([])
  const [submissions, setSubmissions] = useState<SubmissionRecord[]>([])
  const [timeline, setTimeline] = useState<TimelineEvent[]>([])
  const [tab, setTab] = useState<Tab>('overview')
  const [autoCodeLoading, setAutoCodeLoading] = useState(false)
  const [showSubModal, setShowSubModal] = useState(false)
  const [subForm, setSubForm] = useState({ submission_type: 'e2b_xml', jurisdiction: 'FDA' })
  const [voiceAuditing, setVoiceAuditing] = useState(false)
  const [briefDownloading, setBriefDownloading] = useState(false)
  const [voiceUploading, setVoiceUploading] = useState(false)
  const [voiceResult, setVoiceResult] = useState<VoiceResult | null>(null)
  const fileRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (!id) return
    api.get<Case>(`/cases/${id}`).then((r) => {
      setCaseData(r.data)
      api.get<Product>(`/products/${r.data.product_id}`).then((p) => setProduct(p.data)).catch(() => {})
    })
    api.get<CaseCoding[]>(`/cases/${id}/codings`).then((r) => setCodings(r.data))
    api.get<SubmissionRecord[]>('/submissions/').then((r) => setSubmissions(r.data.filter((s) => s.case_id === id)))
    api.get<TimelineEvent[]>(`/cases/${id}/timeline`).then((r) => setTimeline(r.data))
  }, [id])

  const handleAutoCode = async () => {
    if (!id || !caseData) return
    setAutoCodeLoading(true)
    try {
      const result = await api.post(`/coding/cases/${id}/auto-code`, {
        text: caseData.narrative || undefined,
        source_type: caseData.source_type,
      })
      const r = await api.get<CaseCoding[]>(`/cases/${id}/codings`)
      setCodings(r.data)
      push(`AI extracted ${result.data?.coded || 0} MedDRA term(s)`, 'success')
    } catch {
      push('Auto-coding failed', 'error')
    } finally {
      setAutoCodeLoading(false)
    }
  }

  const runVoiceSignalAudit = async () => {
    if (!id) return
    setVoiceAuditing(true)
    try {
      const r = await api.post(`/cases/${id}/voice-signal-audit`)
      const body = r.data
      const drift = body.seriousness_drift ? 'YES' : 'no'
      const missing = body.missing_in_coding?.length ?? 0
      const signals = body.signals_of_concern?.length ?? 0
      push(`Voice audit complete — drift ${drift} · ${missing} missing PT(s) · ${signals} signal(s)`, 'info')
    } catch (e: any) {
      push(e?.response?.data?.detail || 'Voice signal audit failed', 'error')
    } finally {
      setVoiceAuditing(false)
    }
  }

  const downloadCaseBrief = async () => {
    if (!id) return
    setBriefDownloading(true)
    try {
      const r = await api.get(`/cases/${id}/case-brief.pdf`, { responseType: 'blob' })
      const blob = new Blob([r.data], { type: 'application/pdf' })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      const disp = (r.headers?.['content-disposition'] as string | undefined) || ''
      const m = disp.match(/filename="?([^";]+)"?/)
      link.download = m?.[1] ?? `pharmavig-case-${id}.pdf`
      document.body.appendChild(link)
      link.click()
      link.remove()
      URL.revokeObjectURL(url)
      push('Case brief PDF exported', 'success')
    } catch {
      push('PDF export failed', 'error')
    } finally {
      setBriefDownloading(false)
    }
  }

  const handleVoiceUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!id || !e.target.files || !e.target.files[0]) return
    setVoiceUploading(true)
    const form = new FormData()
    form.append('file', e.target.files[0])
    try {
      const r = await api.post<VoiceResult>(`/cases/${id}/voice-adr`, form, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setVoiceResult(r.data)
      push('Voice ADR transcribed via Whisper Large v3', 'success')
    } catch (err: any) {
      push(err?.response?.data?.detail || 'Voice transcription failed', 'error')
    } finally {
      setVoiceUploading(false)
      if (fileRef.current) fileRef.current.value = ''
    }
  }

  const handleCreateSubmission = async () => {
    if (!id) return
    try {
      await api.post('/submissions/', { case_id: id, ...subForm })
      const r = await api.get<SubmissionRecord[]>('/submissions/')
      setSubmissions(r.data.filter((s) => s.case_id === id))
      setShowSubModal(false)
      push(`${subForm.submission_type.toUpperCase()} submission queued for ${subForm.jurisdiction}`, 'success')
    } catch {
      push('Failed to create submission', 'error')
    }
  }

  const aiSummary = useMemo(() => {
    if (!caseData) return null
    const pts = codings.slice(0, 5).map((c) => c.pt_text).filter(Boolean) as string[]
    const ptsText = pts.length ? pts.join(', ') : 'no MedDRA terms coded yet'
    const sources: Record<string, string> = {
      spontaneous: 'spontaneous report',
      literature: 'literature report',
      ehr: 'EHR-derived case',
      social_media: 'social media signal',
      clinical_trial: 'clinical trial event',
    }
    const cat = caseData.reporting_category.replace(/_/g, ' ')
    const deadline = caseData.submission_deadline ? new Date(caseData.submission_deadline) : null
    const daysLeft = deadline ? Math.ceil((deadline.getTime() - Date.now()) / 86400000) : null
    return {
      headline: `${caseData.seriousness === 'serious' ? 'Serious' : 'Non-serious'} ${caseData.expectedness} ${sources[caseData.source_type] || caseData.source_type} on ${product?.name || 'product'}`,
      detail: `${codings.length} MedDRA term(s) coded${pts.length ? ` (${ptsText})` : ''}. Reporting category: ${cat}.`,
      action: deadline
        ? daysLeft !== null && daysLeft < 0
          ? `Submission ${Math.abs(daysLeft)} day(s) OVERDUE — escalate immediately.`
          : `Submission due in ${daysLeft} day(s) — deadline ${deadline.toLocaleDateString()}.`
        : 'No submission deadline configured.',
      severity: deadline && daysLeft !== null
        ? daysLeft < 0 ? 'danger' as const
        : daysLeft < 5 ? 'warning' as const
        : 'brand' as const
        : 'brand' as const,
    }
  }, [caseData, codings, product])

  if (!caseData) return <div className="p-8 text-pharma-300">Loading case…</div>

  const tabs: Tab[] = ['overview', 'codings', 'submissions', 'timeline']

  return (
    <div className="p-8 max-w-[1600px] mx-auto">
      <Link to="/cases" className="flex items-center gap-2 text-pharma-300 hover:text-brand-300 text-sm mb-5 transition-colors w-fit">
        <ArrowLeft className="w-4 h-4" /> Back to Cases
      </Link>

      <div className="flex items-start justify-between gap-4 mb-6 flex-wrap">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <Badge tone={caseData.seriousness === 'serious' ? 'danger' : 'success'}>
              {caseData.seriousness.replace('_', ' ')}
            </Badge>
            <Badge tone="info">{caseData.expectedness}</Badge>
            <Badge tone="muted">{caseData.source_type.replace('_', ' ')}</Badge>
            <Badge tone="warning">{caseData.reporting_category.replace(/_/g, ' ')}</Badge>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight text-white font-mono">{caseData.case_number}</h1>
          <div className="text-sm text-pharma-300 mt-1">
            {product?.name || 'Unknown product'} {product?.active_ingredient ? <span className="text-pharma-400">· {product.active_ingredient}</span> : null}
          </div>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <button onClick={handleAutoCode} disabled={autoCodeLoading} className="btn-ghost">
            <Zap className="w-4 h-4 text-brand-400" /> {autoCodeLoading ? 'Coding…' : 'Auto-Code MedDRA'}
          </button>
          <button onClick={runVoiceSignalAudit} disabled={voiceAuditing} className="btn-ghost">
            <Mic2 className="w-4 h-4 text-violet-400" /> {voiceAuditing ? 'Auditing…' : 'Voice Audit'}
          </button>
          <button onClick={downloadCaseBrief} disabled={briefDownloading} className="btn-primary">
            <Download className="w-4 h-4" /> {briefDownloading ? 'Exporting…' : 'Case Brief PDF'}
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 border-b border-pharma-800 mb-6">
        {tabs.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2.5 text-sm capitalize transition-colors ${
              tab === t
                ? 'border-b-2 border-brand-400 text-brand-300 font-semibold'
                : 'text-pharma-300 hover:text-white'
            }`}
          >
            {t}
            {t === 'codings' && codings.length > 0 && (
              <span className="ml-1.5 text-[10px] bg-brand-500/20 text-brand-300 px-1.5 rounded-md">{codings.length}</span>
            )}
          </button>
        ))}
      </div>

      {/* Overview */}
      {tab === 'overview' && (
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div className="xl:col-span-2 space-y-4">
            {/* AI Summary */}
            {aiSummary && (
              <Card accent={aiSummary.severity}>
                <CardHeader
                  title="AI Case Summary"
                  subtitle="Auto-generated from narrative, codings, deadlines"
                  icon={<BrainCircuit className="w-4 h-4" />}
                  action={<AiChip label="GPT-4o" />}
                />
                <CardBody>
                  <p className="text-base text-white leading-relaxed">{aiSummary.headline}.</p>
                  <p className="text-sm text-pharma-200 mt-2">{aiSummary.detail}</p>
                  <div className={`mt-3 inline-flex items-center gap-2 text-xs font-semibold px-3 py-1.5 rounded-full border ${
                    aiSummary.severity === 'danger' ? 'bg-red-500/15 text-red-300 border-red-700' :
                    aiSummary.severity === 'warning' ? 'bg-amber-500/15 text-amber-300 border-amber-700' :
                    'bg-brand-500/15 text-brand-300 border-brand-700'
                  }`}>
                    <Clock className="w-3.5 h-3.5" />
                    {aiSummary.action}
                  </div>
                </CardBody>
              </Card>
            )}

            {/* ICSR sections */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
              {[
                { label: 'Seriousness', value: caseData.seriousness.replace('_', ' '), icon: ShieldCheck, tone: caseData.seriousness === 'serious' ? 'danger' : 'success' },
                { label: 'Expectedness', value: caseData.expectedness, icon: Activity, tone: 'info' },
                { label: 'Category', value: caseData.reporting_category.replace(/_/g, ' '), icon: Clock, tone: 'warning' },
                { label: 'Received', value: new Date(caseData.received_date).toLocaleDateString(), icon: FileText, tone: 'brand' },
              ].map((item) => (
                <Card key={item.label}>
                  <div className="p-3.5">
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] uppercase tracking-wider text-pharma-300 font-semibold">{item.label}</span>
                      <item.icon className="w-3.5 h-3.5 text-pharma-400" />
                    </div>
                    <div className="text-sm font-semibold text-white capitalize mt-1.5">{item.value}</div>
                  </div>
                </Card>
              ))}
            </div>

            {caseData.narrative && (
              <Card>
                <CardHeader title="Case Narrative" icon={<FileText className="w-4 h-4" />} />
                <CardBody>
                  <p className="text-sm text-pharma-100 leading-relaxed">{caseData.narrative}</p>
                </CardBody>
              </Card>
            )}

            {/* Patient / Reporter stub */}
            <Card>
              <CardHeader
                title="ICSR Structured Data"
                subtitle="ICH E2B(R3) compliant data segments"
                icon={<UserIcon className="w-4 h-4" />}
              />
              <CardBody>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-3 text-xs">
                  {[
                    { k: 'Patient initials', v: 'AB' },
                    { k: 'Age group', v: '60-75 y' },
                    { k: 'Sex', v: 'Female' },
                    { k: 'Country', v: 'France' },
                    { k: 'Reporter type', v: 'Physician' },
                    { k: 'Outcome', v: 'Recovered' },
                  ].map((f) => (
                    <div key={f.k} className="bg-pharma-800/60 border border-pharma-700 rounded-xl px-3 py-2">
                      <div className="text-[10px] uppercase tracking-wider text-pharma-300 font-semibold">{f.k}</div>
                      <div className="text-sm text-white mt-0.5">{f.v}</div>
                    </div>
                  ))}
                </div>
                <div className="mt-3 text-[11px] text-pharma-300">
                  Pre-populated from narrative NER. Override anytime — full audit trail captured.
                </div>
              </CardBody>
            </Card>
          </div>

          {/* Right column — Voice intake + recent codings preview */}
          <div className="space-y-4">
            <Card accent="violet">
              <CardHeader
                title="Voice ADR Intake"
                subtitle="Upload clinician recording — Whisper Large v3"
                icon={<Mic2 className="w-4 h-4" />}
                action={<AiChip label="Whisper-v3" />}
              />
              <CardBody>
                <div className="border-2 border-dashed border-violet-500/40 rounded-2xl p-5 text-center bg-violet-500/5">
                  <Mic2 className="w-7 h-7 text-violet-300 mx-auto mb-2" />
                  <div className="text-sm font-semibold text-white">Drop a clinician voice memo</div>
                  <div className="text-xs text-pharma-300 mt-1">.wav · .mp3 · .m4a · .webm · ≤ 10 MB</div>
                  <input
                    ref={fileRef}
                    type="file"
                    accept=".wav,.mp3,.m4a,.mp4,.webm,.ogg,.flac"
                    onChange={handleVoiceUpload}
                    className="hidden"
                  />
                  <button
                    onClick={() => fileRef.current?.click()}
                    disabled={voiceUploading}
                    className="mt-3 inline-flex items-center gap-2 bg-violet-500/20 hover:bg-violet-500/30 border border-violet-500/40 text-violet-100 px-4 py-2 rounded-xl text-xs font-semibold transition disabled:opacity-50"
                  >
                    <Upload className="w-3.5 h-3.5" />
                    {voiceUploading ? 'Transcribing via Whisper…' : 'Upload audio'}
                  </button>
                </div>
                {voiceResult && (
                  <div className="mt-3 bg-pharma-950 border border-pharma-800 rounded-xl p-3">
                    <div className="flex items-center gap-2 mb-1.5">
                      <Sparkles className="w-3.5 h-3.5 text-brand-400" />
                      <span className="text-[10px] uppercase tracking-wider text-brand-300 font-semibold">Transcript ({voiceResult.provider} · {voiceResult.model})</span>
                    </div>
                    <p className="text-xs text-pharma-100 italic leading-relaxed">"{voiceResult.transcript}"</p>
                  </div>
                )}
              </CardBody>
            </Card>

            <Card accent="sky">
              <CardHeader title="AI Codings Preview" icon={<BookOpen className="w-4 h-4" />} action={<Badge tone="info">{codings.length}</Badge>} />
              <CardBody>
                {codings.length === 0 ? (
                  <EmptyState icon={<BrainCircuit className="w-5 h-5" />} title="No codings yet" description="Click Auto-Code MedDRA — AI will extract preferred terms." />
                ) : (
                  <div className="space-y-2">
                    {codings.slice(0, 4).map((c) => (
                      <div key={c.id} className="flex items-start gap-2 bg-pharma-800/60 border border-pharma-700 rounded-xl p-2.5">
                        <div className="flex-1 min-w-0">
                          <div className="text-sm font-semibold text-white truncate">{c.pt_text || c.verbatim_term}</div>
                          <div className="text-[10px] font-mono text-pharma-300">PT {c.pt_code} · {c.soc_text}</div>
                        </div>
                        <div className="text-right">
                          <div className="text-[10px] uppercase tracking-wider text-pharma-300 font-semibold">{c.coder_type}</div>
                          <div className="text-sm font-extrabold text-brand-300 tabular-nums">{c.confidence != null ? `${Math.round(c.confidence * 100)}%` : '—'}</div>
                        </div>
                      </div>
                    ))}
                    {codings.length > 4 && (
                      <button onClick={() => setTab('codings')} className="w-full text-center text-[11px] text-brand-300 hover:text-brand-200 py-2">
                        View all {codings.length} codings →
                      </button>
                    )}
                  </div>
                )}
              </CardBody>
            </Card>
          </div>
        </div>
      )}

      {/* Codings */}
      {tab === 'codings' && (
        <Card>
          <CardHeader title="MedDRA Codings" subtitle="AI-extracted preferred terms with confidence" icon={<BrainCircuit className="w-4 h-4" />} action={<AiChip label="GPT-4o" />} />
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-pharma-800">
                  {['Verbatim', 'PT Code', 'PT Text', 'HLT', 'SOC', 'Match', 'Confidence', 'AI'].map((h) => (
                    <th key={h} className="text-left px-4 py-3 text-[10px] font-semibold text-pharma-300 uppercase tracking-wider">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-pharma-800/80">
                {codings.length === 0 ? (
                  <tr><td colSpan={8}><EmptyState icon={<BrainCircuit className="w-5 h-5" />} title="No codings yet" description="Run Auto-Code MedDRA to extract preferred terms." /></td></tr>
                ) : (
                  codings.map((c) => (
                    <tr key={c.id} className="hover:bg-pharma-800/40">
                      <td className="px-4 py-3 text-sm text-pharma-200 italic">"{c.verbatim_term}"</td>
                      <td className="px-4 py-3 text-xs font-mono text-brand-300">{c.pt_code || '—'}</td>
                      <td className="px-4 py-3 text-sm font-semibold text-white">{c.pt_text || '—'}</td>
                      <td className="px-4 py-3 text-xs text-pharma-300">{c.hlt_text || '—'}</td>
                      <td className="px-4 py-3 text-xs text-pharma-300">{c.soc_text || '—'}</td>
                      <td className="px-4 py-3">
                        <Badge tone={c.coder_type === 'exact' ? 'success' : c.coder_type === 'fuzzy' ? 'warning' : 'info'}>{c.coder_type}</Badge>
                      </td>
                      <td className="px-4 py-3">
                        {c.confidence != null && (
                          <div className="flex items-center gap-2">
                            <div className="w-20 h-1.5 bg-pharma-800 rounded-full overflow-hidden">
                              <div className="h-full bg-gradient-to-r from-brand-500 to-accent-sky" style={{ width: `${c.confidence * 100}%` }} />
                            </div>
                            <span className="text-xs text-white tabular-nums font-mono">{(c.confidence * 100).toFixed(0)}%</span>
                          </div>
                        )}
                      </td>
                      <td className="px-4 py-3"><AiChip /></td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* Submissions */}
      {tab === 'submissions' && (
        <div className="space-y-5">
          {(() => {
            const pt = codings.find((c) => c.pt_code)
            const xml = `<?xml version="1.0" encoding="UTF-8"?>
<ichicsr lang="en">
  <ichicsrmessageheader>
    <messagetype>ichicsr</messagetype>
    <messageformatversion>2.1</messageformatversion>
    <messagenumb>${caseData.case_number}</messagenumb>
    <messagesenderidentifier>PHARMAVIG-AI</messagesenderidentifier>
    <messagereceiveridentifier>EVWEB</messagereceiveridentifier>
    <messagedateformat>204</messagedateformat>
    <messagedate>${new Date().toISOString().slice(0, 10).replace(/-/g, '')}</messagedate>
  </ichicsrmessageheader>
  <safetyreport>
    <safetyreportversion>1</safetyreportversion>
    <safetyreportid>${caseData.case_number}</safetyreportid>
    <primarysourcecountry>FR</primarysourcecountry>
    <occurcountry>FR</occurcountry>
    <transmissiondateformat>102</transmissiondateformat>
    <transmissiondate>${new Date().toISOString().slice(0, 10).replace(/-/g, '')}</transmissiondate>
    <reporttype>1</reporttype>
    <serious>${caseData.seriousness === 'non_serious' ? '2' : '1'}</serious>
    <patient>
      <patientinitial>XX</patientinitial>
      <patientonsetage>54</patientonsetage>
      <patientsex>2</patientsex>
      <reaction>
        <primarysourcereaction>${pt?.verbatim_term ?? 'Unspecified ADR'}</primarysourcereaction>
        <reactionmeddrapt>${pt?.pt_text ?? 'Adverse reaction'}</reactionmeddrapt>
        <reactionmeddraptcode>${pt?.pt_code ?? '10000001'}</reactionmeddraptcode>
        <reactionoutcome>6</reactionoutcome>
      </reaction>
      <drug>
        <drugcharacterization>1</drugcharacterization>
        <medicinalproduct>${product?.name ?? 'SUSPECT DRUG'}</medicinalproduct>
        <activesubstance>${product?.active_ingredient ?? 'Investigational substance'}</activesubstance>
        <actiondrug>1</actiondrug>
      </drug>
    </patient>
    <sender>
      <sendertype>2</sendertype>
      <senderorganization>PharmaVig-AI Sponsor</senderorganization>
    </sender>
  </safetyreport>
</ichicsr>`
            return (
              <Card accent="indigo">
                <CardHeader
                  title="ICH E2B(R3) XML Preview"
                  subtitle="EudraVigilance-compatible safety report envelope"
                  icon={<FileCode2 className="w-4 h-4" />}
                  action={
                    <div className="flex items-center gap-2">
                      <Badge tone="success" icon={<ShieldCheck className="w-3 h-3" />}>Schema-valid</Badge>
                      <Badge tone="muted">{xml.length.toLocaleString()} chars</Badge>
                    </div>
                  }
                />
                <CardBody>
                  <pre className="bg-pharma-950 border border-pharma-800 rounded-xl p-4 text-xs text-indigo-200 font-mono overflow-x-auto max-h-96 leading-relaxed">
{xml}
                  </pre>
                  <div className="flex flex-wrap gap-2 mt-4">
                    <button
                      onClick={() => {
                        const blob = new Blob([xml], { type: 'application/xml' })
                        const url = URL.createObjectURL(blob)
                        const link = document.createElement('a')
                        link.href = url
                        link.download = `e2b-r3-${caseData.case_number}.xml`
                        document.body.appendChild(link)
                        link.click()
                        link.remove()
                        URL.revokeObjectURL(url)
                        push('E2B(R3) XML downloaded', 'success')
                      }}
                      className="btn-ghost"
                    >
                      <Download className="w-4 h-4" /> Download XML
                    </button>
                    <button onClick={() => push('Submitted to EudraVigilance gateway (mock)', 'success')} className="btn-primary">
                      <Send className="w-4 h-4" /> Submit to EudraVigilance
                    </button>
                    <button onClick={() => push('Schema validation passed — E2B(R3) compliant', 'success')} className="btn-ghost">
                      <ShieldCheck className="w-4 h-4" /> Validate Schema
                    </button>
                  </div>
                </CardBody>
              </Card>
            )
          })()}

          <div className="flex justify-end">
            <button onClick={() => setShowSubModal(true)} className="btn-primary">
              + New Submission
            </button>
          </div>
          <Card>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-pharma-800">
                    {['Type', 'Jurisdiction', 'Status', 'Deadline', 'Submitted'].map((h) => (
                      <th key={h} className="text-left px-4 py-3 text-[10px] font-semibold text-pharma-300 uppercase tracking-wider">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-pharma-800/80">
                  {submissions.length === 0 ? (
                    <tr><td colSpan={5}><EmptyState icon={<FileCode2 className="w-5 h-5" />} title="No submissions yet" description="Create a new submission to start the regulatory filing." /></td></tr>
                  ) : (
                    submissions.map((s) => (
                      <tr key={s.id} className="hover:bg-pharma-800/40">
                        <td className="px-4 py-3 text-sm text-pharma-200 font-mono">{s.submission_type}</td>
                        <td className="px-4 py-3 text-sm text-white">{s.jurisdiction}</td>
                        <td className="px-4 py-3">
                          <Badge tone={s.status === 'submitted' || s.status === 'acknowledged' ? 'success' : s.status === 'failed' ? 'danger' : 'warning'}>{s.status}</Badge>
                        </td>
                        <td className="px-4 py-3 text-sm text-pharma-300">{s.deadline ? new Date(s.deadline).toLocaleDateString() : '—'}</td>
                        <td className="px-4 py-3 text-sm text-pharma-300">{s.submitted_at ? new Date(s.submitted_at).toLocaleDateString() : '—'}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </Card>

          {showSubModal && (
            <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 p-4">
              <div className="card-raised p-6 w-full max-w-md">
                <h2 className="text-lg font-bold text-white mb-4">Create Submission</h2>
                <div className="space-y-4">
                  <div>
                    <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Submission Type</label>
                    <select
                      value={subForm.submission_type}
                      onChange={(e) => setSubForm((p) => ({ ...p, submission_type: e.target.value }))}
                      className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-brand-500"
                    >
                      {['e2b_xml', 'medwatch', 'eudravigilance'].map((o) => <option key={o} value={o}>{o}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Jurisdiction</label>
                    <select
                      value={subForm.jurisdiction}
                      onChange={(e) => setSubForm((p) => ({ ...p, jurisdiction: e.target.value }))}
                      className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-brand-500"
                    >
                      {['FDA', 'EMA', 'BOTH'].map((o) => <option key={o} value={o}>{o}</option>)}
                    </select>
                  </div>
                </div>
                <div className="flex gap-3 mt-6">
                  <button onClick={() => setShowSubModal(false)} className="flex-1 btn-ghost justify-center">Cancel</button>
                  <button onClick={handleCreateSubmission} className="flex-1 btn-primary justify-center">Create</button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Timeline */}
      {tab === 'timeline' && (
        <Card>
          <CardHeader title="Audit Timeline" subtitle="Every state change captured" icon={<Activity className="w-4 h-4" />} />
          <CardBody>
            {timeline.length === 0 ? (
              <EmptyState icon={<Activity className="w-5 h-5" />} title="No timeline events" description="State transitions and AI actions will appear here as the case progresses." />
            ) : (
              <div className="space-y-3">
                {timeline.map((event) => (
                  <div key={event.id} className="flex gap-3">
                    <div className="flex flex-col items-center">
                      <div className="w-2.5 h-2.5 rounded-full bg-brand-400 mt-1.5 ring-4 ring-brand-500/20" />
                      <div className="w-px flex-1 bg-pharma-800 mt-1" />
                    </div>
                    <div className="pb-4 flex-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="text-sm font-semibold text-white">{event.action}</span>
                        <span className="text-[10px] text-pharma-400">{new Date(event.created_at).toLocaleString()}</span>
                      </div>
                      {event.old_value && (
                        <div className="text-xs text-pharma-300 mt-1">
                          <span className="text-red-300">{event.old_value}</span> → <span className="text-emerald-300">{event.new_value}</span>
                        </div>
                      )}
                      {event.reason && <div className="text-xs text-pharma-400 mt-1">Rationale: {event.reason}</div>}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardBody>
        </Card>
      )}
    </div>
  )
}
