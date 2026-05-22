import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client'
import type { Case, Product } from '../api/types'
import { useAuthStore } from '../store/authStore'
import { Plus, ChevronRight, Clock, CheckCircle, Search, ChevronLeft } from 'lucide-react'

const STAFF_ROLES = ['pv_officer', 'safety_scientist', 'regulatory_affairs', 'medical_monitor', 'qppv', 'db_manager', 'it_admin']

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

const seriousnessColor = {
  serious: 'bg-red-900/40 text-red-300 border border-red-700',
  non_serious: 'bg-green-900/40 text-green-300 border border-green-700',
}

const statusColor: Record<string, string> = {
  new: 'bg-blue-900/40 text-blue-300 border border-blue-700',
  in_review: 'bg-yellow-900/40 text-yellow-300 border border-yellow-700',
  submitted: 'bg-teal-900/40 text-teal-300 border border-teal-700',
  closed: 'bg-slate-900/40 text-slate-300 border border-slate-700',
}

function isOverdue(deadline: string | null): boolean {
  if (!deadline) return false
  return new Date(deadline) < new Date()
}

export default function CasesPage() {
  const { user } = useAuthStore()
  const [cases, setCases] = useState<Case[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [statusFilter, setStatusFilter] = useState('')
  const [sourceFilter, setSourceFilter] = useState('')
  const [seriousnessFilter, setSeriousnessFilter] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const PAGE_SIZE = 10

  const showToast = (message: string, type: 'success' | 'error' = 'success') =>
    setToast({ message, type })

  const [form, setForm] = useState({
    product_id: '',
    source_type: 'spontaneous',
    seriousness: 'non_serious',
    expectedness: 'unexpected',
    reporting_category: 'periodic',
    narrative: '',
  })

  const fetchCases = async () => {
    const params = new URLSearchParams()
    if (statusFilter) params.set('status', statusFilter)
    if (sourceFilter) params.set('source_type', sourceFilter)
    if (seriousnessFilter) params.set('seriousness', seriousnessFilter)
    const r = await api.get<Case[]>(`/cases/?${params}`)
    setCases(r.data)
    setLoading(false)
  }

  useEffect(() => {
    api.get<Product[]>('/products/').then((r) => setProducts(r.data))
    fetchCases()
  }, [statusFilter, sourceFilter, seriousnessFilter])

  const handleCreate = async () => {
    if (!form.product_id) {
      showToast('Select a product', 'error')
      return
    }
    try {
      const r = await api.post('/cases/', form)
      const caseNum = r.data?.case_number || 'new case'
      setShowModal(false)
      setForm({ product_id: '', source_type: 'spontaneous', seriousness: 'non_serious', expectedness: 'unexpected', reporting_category: 'periodic', narrative: '' })
      await fetchCases()
      showToast(`Case ${caseNum} created successfully`)
    } catch {
      showToast('Failed to create case', 'error')
    }
  }

  const productName = (id: string) => products.find((p) => p.id === id)?.name || id

  const filteredCases = cases.filter((c) => {
    if (!searchQuery) return true
    const q = searchQuery.toLowerCase()
    return (
      c.case_number.toLowerCase().includes(q) ||
      productName(c.product_id).toLowerCase().includes(q) ||
      c.source_type.toLowerCase().includes(q) ||
      c.seriousness.toLowerCase().includes(q) ||
      c.status.toLowerCase().includes(q)
    )
  })

  const totalPages = Math.max(1, Math.ceil(filteredCases.length / PAGE_SIZE))
  const pagedCases = filteredCases.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE)

  return (
    <div className="p-8">
      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Cases</h1>
          <p className="text-pharma-400 text-sm">Individual Case Safety Reports (ICSR)</p>
        </div>
        {user && STAFF_ROLES.includes(user.role) && (
          <button
            onClick={() => setShowModal(true)}
            className="flex items-center gap-2 bg-teal-600 hover:bg-teal-500 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors"
          >
            <Plus className="w-4 h-4" /> New Case
          </button>
        )}
      </div>

      {/* Search */}
      <div className="relative mb-4">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-pharma-500 pointer-events-none" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => { setSearchQuery(e.target.value); setCurrentPage(1) }}
          placeholder="Search by case number, product, source, status..."
          className="w-full bg-pharma-900 border border-pharma-700 text-sm text-white placeholder-pharma-500 rounded-lg pl-9 pr-4 py-2.5 focus:outline-none focus:border-teal-600"
        />
      </div>

      {/* Filters */}
      <div className="flex gap-3 mb-6">
        {[
          { label: 'All Status', value: '', set: setStatusFilter, options: ['new', 'in_review', 'submitted', 'closed'] },
          { label: 'All Sources', value: '', set: setSourceFilter, options: ['spontaneous', 'literature', 'social_media', 'ehr', 'clinical_trial'] },
          { label: 'All Seriousness', value: '', set: setSeriousnessFilter, options: ['serious', 'non_serious'] },
        ].map((f, i) => (
          <select
            key={i}
            onChange={(e) => f.set(e.target.value)}
            className="bg-pharma-900 border border-pharma-700 text-sm text-pharma-300 rounded-lg px-3 py-2 focus:outline-none"
          >
            <option value="">{f.label}</option>
            {f.options.map((o) => (
              <option key={o} value={o}>{o.replace('_', ' ')}</option>
            ))}
          </select>
        ))}
      </div>

      {/* Table */}
      <div className="bg-pharma-900 border border-pharma-800 rounded-xl overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-pharma-800">
              {['Case No.', 'Product', 'Source', 'Seriousness', 'Expectedness', 'Status', 'Deadline', ''].map((h) => (
                <th key={h} className="text-left px-4 py-3 text-xs font-medium text-pharma-400 uppercase tracking-wider">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-pharma-800">
            {loading ? (
              <tr><td colSpan={8} className="px-4 py-8 text-center text-pharma-500">Loading...</td></tr>
            ) : filteredCases.length === 0 ? (
              <tr><td colSpan={8} className="px-4 py-8 text-center text-pharma-500">No cases found</td></tr>
            ) : (
              pagedCases.map((c) => (
                <tr key={c.id} className="hover:bg-pharma-800/50 transition-colors">
                  <td className="px-4 py-3 text-sm font-mono text-teal-400">{c.case_number}</td>
                  <td className="px-4 py-3 text-sm text-white">{productName(c.product_id)}</td>
                  <td className="px-4 py-3 text-sm text-pharma-300 capitalize">{c.source_type.replace('_', ' ')}</td>
                  <td className="px-4 py-3">
                    <span className={`text-xs px-2 py-1 rounded-full ${seriousnessColor[c.seriousness as keyof typeof seriousnessColor] || ''}`}>
                      {c.seriousness.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm text-pharma-300 capitalize">{c.expectedness}</td>
                  <td className="px-4 py-3">
                    <span className={`text-xs px-2 py-1 rounded-full ${statusColor[c.status] || ''}`}>
                      {c.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    {c.submission_deadline ? (
                      <div className={`flex items-center gap-1 text-xs ${isOverdue(c.submission_deadline) ? 'text-red-400' : 'text-pharma-400'}`}>
                        <Clock className="w-3 h-3" />
                        {new Date(c.submission_deadline).toLocaleDateString()}
                        {isOverdue(c.submission_deadline) && <span className="text-red-400 font-bold">OVERDUE</span>}
                      </div>
                    ) : (
                      <span className="text-pharma-600 text-xs">—</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    <Link to={`/cases/${c.id}`} className="text-pharma-400 hover:text-teal-400 transition-colors">
                      <ChevronRight className="w-4 h-4" />
                    </Link>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {!loading && filteredCases.length > 0 && (
        <div className="flex items-center justify-between mt-4 px-1">
          <span className="text-xs text-pharma-400">
            Displaying {Math.min((currentPage - 1) * PAGE_SIZE + 1, filteredCases.length)}–{Math.min(currentPage * PAGE_SIZE, filteredCases.length)} of {filteredCases.length} case{filteredCases.length !== 1 ? 's' : ''}
          </span>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
              disabled={currentPage === 1}
              className="flex items-center gap-1 text-xs text-pharma-300 hover:text-white disabled:opacity-40 border border-pharma-700 px-2 py-1 rounded-lg transition-colors"
            >
              <ChevronLeft className="w-3.5 h-3.5" /> Previous
            </button>
            <span className="text-xs text-pharma-400">
              Page {currentPage} of {totalPages}
            </span>
            <button
              onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
              disabled={currentPage === totalPages}
              className="flex items-center gap-1 text-xs text-pharma-300 hover:text-white disabled:opacity-40 border border-pharma-700 px-2 py-1 rounded-lg transition-colors"
            >
              Next <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      )}

      {/* Create Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4">
          <div className="bg-pharma-900 border border-pharma-700 rounded-2xl p-6 w-full max-w-lg">
            <h2 className="text-lg font-bold text-white mb-4">Create New Case</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-xs text-pharma-400 mb-1">Product *</label>
                <select
                  value={form.product_id}
                  onChange={(e) => setForm((p) => ({ ...p, product_id: e.target.value }))}
                  className="w-full bg-pharma-950 border border-pharma-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                >
                  <option value="">Select product...</option>
                  {products.map((p) => (
                    <option key={p.id} value={p.id}>{p.name}</option>
                  ))}
                </select>
              </div>
              {[
                { label: 'Source Type', key: 'source_type', options: ['spontaneous', 'literature', 'social_media', 'ehr', 'clinical_trial'] },
                { label: 'Seriousness', key: 'seriousness', options: ['serious', 'non_serious'] },
                { label: 'Expectedness', key: 'expectedness', options: ['expected', 'unexpected'] },
                { label: 'Reporting Category', key: 'reporting_category', options: ['expedited_7day', 'expedited_15day', 'periodic'] },
              ].map((f) => (
                <div key={f.key}>
                  <label className="block text-xs text-pharma-400 mb-1">{f.label}</label>
                  <select
                    value={form[f.key as keyof typeof form]}
                    onChange={(e) => setForm((p) => ({ ...p, [f.key]: e.target.value }))}
                    className="w-full bg-pharma-950 border border-pharma-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none"
                  >
                    {f.options.map((o) => <option key={o} value={o}>{o.replace(/_/g, ' ')}</option>)}
                  </select>
                </div>
              ))}
              <div>
                <label className="block text-xs text-pharma-400 mb-1">Narrative</label>
                <textarea
                  value={form.narrative}
                  onChange={(e) => setForm((p) => ({ ...p, narrative: e.target.value }))}
                  rows={3}
                  placeholder="Patient experienced..."
                  className="w-full bg-pharma-950 border border-pharma-700 rounded-lg px-3 py-2 text-sm text-white placeholder-pharma-600 focus:outline-none resize-none"
                />
              </div>
            </div>
            <div className="flex gap-3 mt-6">
              <button onClick={() => setShowModal(false)} className="flex-1 border border-pharma-700 text-pharma-300 py-2 rounded-lg text-sm hover:bg-pharma-800 transition-colors">
                Cancel
              </button>
              <button onClick={handleCreate} className="flex-1 bg-teal-600 hover:bg-teal-500 text-white py-2 rounded-lg text-sm font-medium transition-colors">
                Create Case
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
