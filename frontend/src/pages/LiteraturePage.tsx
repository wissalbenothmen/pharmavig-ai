import { useEffect, useState } from 'react'
import api from '../api/client'
import type { LiteratureArticle } from '../api/types'
import { Plus, BookOpen, CheckCircle } from 'lucide-react'

function Toast({ message, type, onClose }: { message: string; type: 'success' | 'error'; onClose: () => void }) {
  useEffect(() => {
    const t = setTimeout(onClose, 4000)
    return () => clearTimeout(t)
  }, [onClose])
  return (
    <div className={`fixed top-4 right-4 z-[9999] flex items-center gap-3 px-4 py-3 rounded-xl shadow-lg border text-sm font-medium ${type === 'success' ? 'bg-teal-900 border-teal-600 text-teal-200' : 'bg-red-900 border-red-600 text-red-200'}`}>
      <CheckCircle className="w-4 h-4 flex-shrink-0" />
      {message}
      <button onClick={onClose} className="ml-2 opacity-60 hover:opacity-100">✕</button>
    </div>
  )
}

const statusColors: Record<string, string> = {
  pending: 'bg-yellow-900/40 text-yellow-300 border border-yellow-700',
  reviewed: 'bg-blue-900/40 text-blue-300 border border-blue-700',
  icsr_created: 'bg-teal-900/40 text-teal-300 border border-teal-700',
  irrelevant: 'bg-slate-800 text-slate-400 border border-slate-600',
}

export default function LiteraturePage() {
  const [articles, setArticles] = useState<LiteratureArticle[]>([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [statusFilter, setStatusFilter] = useState('')
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [form, setForm] = useState({ pmid: '', title: '', journal: '', abstract: '', relevance_score: '' })

  const showToast = (message: string, type: 'success' | 'error' = 'success') =>
    setToast({ message, type })

  const fetchArticles = async () => {
    const params = statusFilter ? `?status=${statusFilter}` : ''
    const r = await api.get<LiteratureArticle[]>(`/literature/${params}`)
    setArticles(r.data)
    setLoading(false)
  }

  useEffect(() => { fetchArticles() }, [statusFilter])

  const handleCreate = async () => {
    if (!form.pmid || !form.title) {
      showToast('PMID and title are required', 'error')
      return
    }
    try {
      await api.post('/literature/', {
        pmid: form.pmid,
        title: form.title,
        journal: form.journal || undefined,
        abstract: form.abstract || undefined,
        relevance_score: form.relevance_score ? parseFloat(form.relevance_score) : undefined,
      })
      setShowModal(false)
      setForm({ pmid: '', title: '', journal: '', abstract: '', relevance_score: '' })
      await fetchArticles()
      showToast(`Article PMID ${form.pmid} added to monitoring queue`)
    } catch {
      showToast('Failed to add article', 'error')
    }
  }

  const markStatus = async (id: string, status: string) => {
    try {
      if (status === 'icsr_created') {
        await api.post(`/literature/${id}/mark-icsr-created`)
        showToast('Article marked as ICSR created')
      } else {
        await api.patch(`/literature/${id}/status?status=${status}`)
        showToast(status === 'irrelevant' ? 'Article marked as irrelevant' : `Article status updated to "${status}"`)
      }
      fetchArticles()
    } catch {
      showToast('Failed to update article status', 'error')
    }
  }

  return (
    <div className="p-8">
      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Literature Monitoring</h1>
          <p className="text-pharma-400 text-sm">PubMed article screening for ICSRs</p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="flex items-center gap-2 bg-teal-600 hover:bg-teal-500 text-white px-4 py-2 rounded-lg text-sm font-medium"
        >
          <Plus className="w-4 h-4" /> Add Article
        </button>
      </div>

      <div className="mb-6">
        <select
          onChange={(e) => setStatusFilter(e.target.value)}
          className="bg-pharma-900 border border-pharma-700 text-sm text-pharma-300 rounded-lg px-3 py-2 focus:outline-none"
        >
          <option value="">All Status</option>
          {['pending', 'reviewed', 'icsr_created', 'irrelevant'].map((s) => (
            <option key={s} value={s}>{s.replace('_', ' ')}</option>
          ))}
        </select>
      </div>

      <div className="space-y-3">
        {loading ? (
          <div className="text-pharma-500">Loading...</div>
        ) : articles.length === 0 ? (
          <div className="text-center py-12">
            <BookOpen className="w-8 h-8 text-pharma-600 mx-auto mb-2" />
            <p className="text-pharma-500 text-sm">No articles found</p>
          </div>
        ) : (
          articles.map((a) => (
            <div key={a.id} className="bg-pharma-900 border border-pharma-800 rounded-xl p-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="text-xs font-mono text-teal-400">PMID: {a.pmid}</span>
                    <span className={`text-xs px-2 py-0.5 rounded-full ${statusColors[a.status] || ''}`}>
                      {a.status.replace('_', ' ')}
                    </span>
                    {a.relevance_score != null && (
                      <span className="text-xs text-pharma-400">
                        Relevance: {(a.relevance_score * 100).toFixed(0)}%
                      </span>
                    )}
                  </div>
                  <h3 className="text-sm font-medium text-white mb-1">{a.title}</h3>
                  {a.journal && <p className="text-xs text-pharma-400">{a.journal}</p>}
                </div>
                <div className="flex gap-2 flex-shrink-0">
                  {a.status === 'pending' && (
                    <>
                      <button
                        onClick={() => markStatus(a.id, 'icsr_created')}
                        className="text-xs bg-teal-600/20 border border-teal-700 text-teal-400 px-3 py-1 rounded-lg hover:bg-teal-600/30 transition-colors"
                      >
                        Mark ICSR
                      </button>
                      <button
                        onClick={() => markStatus(a.id, 'irrelevant')}
                        className="text-xs bg-pharma-800 border border-pharma-700 text-pharma-400 px-3 py-1 rounded-lg hover:bg-pharma-700 transition-colors"
                      >
                        Irrelevant
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4">
          <div className="bg-pharma-900 border border-pharma-700 rounded-2xl p-6 w-full max-w-lg">
            <h2 className="text-lg font-bold text-white mb-4">Add Literature Article</h2>
            <div className="space-y-4">
              {[
                { label: 'PMID *', key: 'pmid', placeholder: '38123456' },
                { label: 'Title *', key: 'title', placeholder: 'Adverse events of...' },
                { label: 'Journal', key: 'journal', placeholder: 'N Engl J Med' },
              ].map((f) => (
                <div key={f.key}>
                  <label className="block text-xs text-pharma-400 mb-1">{f.label}</label>
                  <input
                    value={form[f.key as keyof typeof form]}
                    onChange={(e) => setForm((p) => ({ ...p, [f.key]: e.target.value }))}
                    placeholder={f.placeholder}
                    className="w-full bg-pharma-950 border border-pharma-700 rounded-lg px-3 py-2 text-sm text-white placeholder-pharma-600 focus:outline-none"
                  />
                </div>
              ))}
              <div>
                <label className="block text-xs text-pharma-400 mb-1">Abstract</label>
                <textarea
                  value={form.abstract}
                  onChange={(e) => setForm((p) => ({ ...p, abstract: e.target.value }))}
                  rows={3}
                  className="w-full bg-pharma-950 border border-pharma-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none resize-none"
                />
              </div>
            </div>
            <div className="flex gap-3 mt-6">
              <button onClick={() => setShowModal(false)} className="flex-1 border border-pharma-700 text-pharma-300 py-2 rounded-lg text-sm">Cancel</button>
              <button onClick={handleCreate} className="flex-1 bg-teal-600 text-white py-2 rounded-lg text-sm font-medium">Add Article</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
