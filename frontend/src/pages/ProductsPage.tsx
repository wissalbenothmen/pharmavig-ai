import { useEffect, useState } from 'react'
import api from '../api/client'
import type { Product } from '../api/types'
import { useAuthStore } from '../store/authStore'
import { Plus, Package, X, CheckCircle } from 'lucide-react'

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

// SmPC events tag input - renders pills instead of raw JSON
function SmpcTagInput({
  tags,
  onAdd,
  onRemove,
}: {
  tags: string[]
  onAdd: (tag: string) => void
  onRemove: (tag: string) => void
}) {
  const [inputVal, setInputVal] = useState('')

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if ((e.key === 'Enter' || e.key === ',') && inputVal.trim()) {
      e.preventDefault()
      const tag = inputVal.trim().toLowerCase()
      if (tag && !tags.includes(tag)) onAdd(tag)
      setInputVal('')
    }
    if (e.key === 'Backspace' && !inputVal && tags.length > 0) {
      onRemove(tags[tags.length - 1])
    }
  }

  return (
    <div className="w-full bg-pharma-950 border border-pharma-700 rounded-lg px-3 py-2 flex flex-wrap gap-1.5 items-center min-h-[42px] focus-within:border-teal-600 transition-colors">
      {tags.map((tag) => (
        <span key={tag} className="flex items-center gap-1 bg-teal-700/30 text-teal-300 border border-teal-700/50 text-xs px-2 py-0.5 rounded-full">
          {tag}
          <button type="button" onClick={() => onRemove(tag)} className="opacity-60 hover:opacity-100 ml-0.5">
            <X className="w-3 h-3" />
          </button>
        </span>
      ))}
      <input
        value={inputVal}
        onChange={(e) => setInputVal(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder={tags.length === 0 ? 'Type AE term and press Enter…' : ''}
        className="flex-1 min-w-[140px] bg-transparent text-sm text-white placeholder-pharma-600 outline-none"
      />
    </div>
  )
}

export default function ProductsPage() {
  const { user } = useAuthStore()
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' } | null>(null)
  const [smpcTags, setSmpcTags] = useState<string[]>([])
  const [form, setForm] = useState({
    name: '',
    active_ingredient: '',
    authorization_number: '',
    sponsor_company: '',
  })

  const showToast = (message: string, type: 'success' | 'error' = 'success') =>
    setToast({ message, type })

  const fetchProducts = async () => {
    const r = await api.get<Product[]>('/products/')
    setProducts(r.data)
    setLoading(false)
  }

  useEffect(() => { fetchProducts() }, [])

  const handleCreate = async () => {
    if (!form.name || !form.active_ingredient) {
      showToast('Name and active ingredient are required', 'error')
      return
    }
    try {
      await api.post('/products/', {
        name: form.name,
        active_ingredient: form.active_ingredient,
        authorization_number: form.authorization_number || undefined,
        sponsor_company: form.sponsor_company || undefined,
        smpc_events_json: smpcTags.length > 0 ? JSON.stringify(smpcTags) : undefined,
      })
      setShowModal(false)
      setForm({ name: '', active_ingredient: '', authorization_number: '', sponsor_company: '' })
      setSmpcTags([])
      await fetchProducts()
      showToast(`Product "${form.name}" added successfully`)
    } catch {
      showToast('Failed to create product', 'error')
    }
  }

  // Parse smpc_events_json into an array for display
  function parseSmpcEvents(json: string | null): string[] {
    if (!json) return []
    try {
      const parsed = JSON.parse(json)
      return Array.isArray(parsed) ? parsed : []
    } catch {
      return [json]
    }
  }

  return (
    <div className="p-8">
      {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white">Products</h1>
          <p className="text-pharma-400 text-sm">Medicinal products under pharmacovigilance</p>
        </div>
        {user && STAFF_ROLES.includes(user.role) && (
          <button
            onClick={() => setShowModal(true)}
            className="flex items-center gap-2 bg-teal-600 hover:bg-teal-500 text-white px-4 py-2 rounded-lg text-sm font-medium"
          >
            <Plus className="w-4 h-4" /> Add Product
          </button>
        )}
      </div>

      {loading ? (
        <div className="text-pharma-400">Loading...</div>
      ) : products.length === 0 ? (
        <div className="text-center py-12">
          <Package className="w-8 h-8 text-pharma-600 mx-auto mb-2" />
          <p className="text-pharma-500 text-sm">No products yet</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {products.map((p) => {
            const smpcEvents = parseSmpcEvents(p.smpc_events_json)
            return (
              <div key={p.id} className="bg-pharma-900 border border-pharma-800 rounded-xl p-5">
                <div className="flex items-center gap-3 mb-3">
                  <div className="bg-teal-600/20 p-2 rounded-lg">
                    <Package className="w-4 h-4 text-teal-400" />
                  </div>
                  <div>
                    <div className="text-sm font-semibold text-white">{p.name}</div>
                    <div className="text-xs text-pharma-400">{p.active_ingredient}</div>
                  </div>
                </div>
                {p.authorization_number && (
                  <div className="text-xs text-pharma-500 mb-1">
                    Auth: <span className="font-mono text-pharma-300">{p.authorization_number}</span>
                  </div>
                )}
                {p.sponsor_company && (
                  <div className="text-xs text-pharma-500 mb-2">Sponsor: {p.sponsor_company}</div>
                )}
                {smpcEvents.length > 0 && (
                  <div className="mb-2">
                    <div className="text-xs text-pharma-500 mb-1">SmPC Events:</div>
                    <div className="flex flex-wrap gap-1">
                      {smpcEvents.map((ev) => (
                        <span key={ev} className="text-xs bg-pharma-800 text-pharma-300 border border-pharma-700 px-2 py-0.5 rounded-full">
                          {ev}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
                <div className="mt-2 flex items-center gap-2">
                  <span className={`text-xs px-2 py-0.5 rounded-full ${p.is_active ? 'bg-green-900/40 text-green-400 border border-green-700' : 'bg-slate-800 text-slate-400'}`}>
                    {p.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {showModal && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4">
          <div className="bg-pharma-900 border border-pharma-700 rounded-2xl p-6 w-full max-w-lg">
            <h2 className="text-lg font-bold text-white mb-4">Add Product</h2>
            <div className="space-y-4">
              {[
                { label: 'Product Name *', key: 'name', placeholder: 'Metformin 500mg' },
                { label: 'Active Ingredient *', key: 'active_ingredient', placeholder: 'Metformin HCl' },
                { label: 'Authorization Number', key: 'authorization_number', placeholder: 'EU/1/21/001' },
                { label: 'Sponsor Company', key: 'sponsor_company', placeholder: 'PharmaCorp Inc.' },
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
                <label className="block text-xs text-pharma-400 mb-1">SmPC Expected Events <span className="text-pharma-600">(type and press Enter to add)</span></label>
                <SmpcTagInput
                  tags={smpcTags}
                  onAdd={(tag) => setSmpcTags((prev) => [...prev, tag])}
                  onRemove={(tag) => setSmpcTags((prev) => prev.filter((t) => t !== tag))}
                />
              </div>
            </div>
            <div className="flex gap-3 mt-6">
              <button onClick={() => { setShowModal(false); setSmpcTags([]) }} className="flex-1 border border-pharma-700 text-pharma-300 py-2 rounded-lg text-sm">Cancel</button>
              <button onClick={handleCreate} className="flex-1 bg-teal-600 text-white py-2 rounded-lg text-sm font-medium">Add Product</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
