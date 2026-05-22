import { useState, FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { Pill, Shield, Sparkles, Activity, FileCheck2 } from 'lucide-react'

const ROLES = [
  'pv_officer',
  'safety_scientist',
  'regulatory_affairs',
  'medical_monitor',
  'qppv',
  'db_manager',
  'lit_analyst',
  'it_admin',
]

export default function LoginPage() {
  const navigate = useNavigate()
  const { login, register } = useAuthStore()
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const [form, setForm] = useState({
    email: 'pv@pharmavigai.com',
    password: 'PVOfficer2026!',
    full_name: '',
    role: 'pv_officer',
    organization: '',
  })

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setForm((p) => ({ ...p, [e.target.name]: e.target.value }))
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      if (mode === 'login') {
        await login(form.email, form.password)
        navigate('/')
      } else {
        await register({
          email: form.email,
          password: form.password,
          full_name: form.full_name,
          role: form.role,
          organization: form.organization,
        })
        await login(form.email, form.password)
        navigate('/')
      }
    } catch (err: unknown) {
      const msg =
        err && typeof err === 'object' && 'response' in err
          ? (err as { response?: { data?: { detail?: string } } }).response?.data?.detail
          : undefined
      setError(typeof msg === 'string' ? msg : 'Authentication failed. Check credentials.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-pharma-950">
      {/* Aurora field */}
      <div className="absolute inset-0 bg-aurora" />
      <div className="absolute inset-0 opacity-60">
        <div className="absolute -top-32 -left-20 w-[36rem] h-[36rem] rounded-full bg-brand-500/15 blur-3xl" />
        <div className="absolute -bottom-40 -right-20 w-[36rem] h-[36rem] rounded-full bg-accent-indigo/15 blur-3xl" />
      </div>

      <div className="relative grid grid-cols-1 lg:grid-cols-2 min-h-screen">
        {/* Left — Brand panel */}
        <div className="hidden lg:flex flex-col justify-between p-12">
          <div className="flex items-center gap-3">
            <div className="relative">
              <div className="absolute inset-0 bg-brand-500/40 blur-md rounded-xl" />
              <div className="relative bg-gradient-to-br from-brand-400 to-accent-sky p-2.5 rounded-xl shadow-glow-brand">
                <Pill className="w-6 h-6 text-pharma-950" />
              </div>
            </div>
            <div>
              <div className="font-extrabold text-white text-lg leading-none">PharmaVig <span className="gradient-text">AI</span></div>
              <div className="text-[11px] text-pharma-300 tracking-[0.18em] uppercase mt-1">Signal Intelligence Platform</div>
            </div>
          </div>

          <div className="max-w-lg">
            <span className="inline-flex items-center gap-2 chip-ai mb-4">
              <Sparkles className="w-3 h-3" /> AI-NATIVE PHARMACOVIGILANCE
            </span>
            <h1 className="text-4xl xl:text-5xl font-extrabold tracking-tight text-white leading-[1.05]">
              Detect adverse drug events <span className="gradient-text">before</span> regulators do.
            </h1>
            <p className="text-pharma-200 mt-5 text-base leading-relaxed">
              Enterprise pharmacovigilance with GPT-4o-powered MedDRA coding, Whisper voice ADR intake,
              and PRR/ROR signal detection — all wrapped in an ICH E2B(R3)-compliant audit trail.
            </p>
            <div className="grid grid-cols-3 gap-3 mt-8">
              {[
                { icon: Sparkles,  k: 'AI', v: 'GPT-4o coding' },
                { icon: Activity,  k: 'Realtime', v: 'PRR/ROR signals' },
                { icon: FileCheck2, k: 'Compliant', v: 'ICH E2B(R3)' },
              ].map((b) => (
                <div key={b.k} className="card p-3">
                  <b.icon className="w-4 h-4 text-brand-400 mb-2" />
                  <div className="text-[10px] uppercase tracking-wider text-pharma-300 font-semibold">{b.k}</div>
                  <div className="text-xs text-white mt-0.5">{b.v}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-2 text-xs text-pharma-300">
            <Shield className="w-3.5 h-3.5 text-brand-400" />
            GVP Module VI · GDPR · EU AI Act high-risk ready
          </div>
        </div>

        {/* Right — Form */}
        <div className="flex items-center justify-center p-6">
          <div className="w-full max-w-md">
            <div className="lg:hidden flex flex-col items-center text-center mb-6">
              <div className="relative">
                <div className="absolute inset-0 bg-brand-500/40 blur-md rounded-xl" />
                <div className="relative bg-gradient-to-br from-brand-400 to-accent-sky p-2.5 rounded-xl">
                  <Pill className="w-6 h-6 text-pharma-950" />
                </div>
              </div>
              <h2 className="text-xl font-extrabold text-white mt-3">PharmaVig <span className="gradient-text">AI</span></h2>
              <p className="text-[11px] text-pharma-300 uppercase tracking-[0.18em] mt-1">Signal Intelligence</p>
            </div>

            <div className="card p-7">
              <div className="text-xs uppercase tracking-[0.18em] text-brand-300 font-semibold mb-1">Welcome</div>
              <h2 className="text-2xl font-extrabold text-white tracking-tight">
                {mode === 'login' ? 'Sign in to PharmaVig AI' : 'Create your account'}
              </h2>
              <p className="text-xs text-pharma-300 mt-1">
                {mode === 'login' ? 'Use your institutional credentials' : 'Beta access — pharmacovigilance teams only'}
              </p>

              <div className="flex gap-2 mt-5 mb-5 bg-pharma-950 rounded-xl p-1">
                {(['login', 'register'] as const).map((m) => (
                  <button
                    key={m}
                    type="button"
                    onClick={() => setMode(m)}
                    className={`flex-1 py-2 rounded-lg text-xs font-semibold uppercase tracking-wider transition-colors ${
                      mode === m
                        ? 'bg-brand-500 text-pharma-950 shadow-glow-brand'
                        : 'text-pharma-300 hover:text-white'
                    }`}
                  >
                    {m === 'login' ? 'Sign In' : 'Register'}
                  </button>
                ))}
              </div>

              <form onSubmit={handleSubmit} className="space-y-3">
                {mode === 'register' && (
                  <div>
                    <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Full name</label>
                    <input
                      name="full_name"
                      value={form.full_name}
                      onChange={handleChange}
                      required
                      placeholder="Dr. Jane Smith"
                      className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white placeholder-pharma-500 focus:outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/30 transition"
                    />
                  </div>
                )}

                <div>
                  <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Email</label>
                  <input
                    name="email"
                    type="email"
                    value={form.email}
                    onChange={handleChange}
                    required
                    placeholder="dr.chen@institution.com"
                    className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white placeholder-pharma-500 focus:outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/30 transition"
                  />
                </div>

                <div>
                  <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Password</label>
                  <input
                    name="password"
                    type="password"
                    value={form.password}
                    onChange={handleChange}
                    required
                    placeholder="••••••••"
                    className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white placeholder-pharma-500 focus:outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-500/30 transition"
                  />
                </div>

                {mode === 'register' && (
                  <>
                    <div>
                      <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Role</label>
                      <select
                        name="role"
                        value={form.role}
                        onChange={handleChange}
                        className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-brand-500"
                      >
                        {ROLES.map((r) => (
                          <option key={r} value={r}>
                            {r.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-[10px] uppercase tracking-wider text-pharma-300 font-semibold mb-1">Organization</label>
                      <input
                        name="organization"
                        value={form.organization}
                        onChange={handleChange}
                        placeholder="NovaPharma Inc."
                        className="w-full bg-pharma-950 border border-pharma-700 rounded-xl px-3 py-2.5 text-sm text-white placeholder-pharma-500 focus:outline-none focus:border-brand-500"
                      />
                    </div>
                  </>
                )}

                {error && (
                  <div className="bg-red-950/60 border border-red-700 rounded-xl px-3 py-2 text-xs text-red-200">
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full inline-flex items-center justify-center gap-2 bg-brand-500 hover:bg-brand-400 disabled:opacity-50 text-pharma-950 font-bold py-2.5 rounded-xl text-sm shadow-glow-brand transition-colors"
                >
                  {loading ? 'Please wait…' : mode === 'login' ? 'Sign in →' : 'Create account →'}
                </button>
              </form>

              <div className="mt-5 flex items-center gap-2 text-[11px] text-pharma-300">
                <Shield className="w-3 h-3 text-brand-400" />
                <span>Enterprise pharmacovigilance · ICH E2B(R3) compliant · GVP Module VI</span>
              </div>

              <div className="mt-4 text-[10px] text-pharma-400 leading-relaxed border-t border-pharma-800 pt-3">
                <div className="uppercase tracking-wider text-pharma-300 font-semibold mb-1">Demo credentials</div>
                <div>PV Officer · pv@pharmavigai.com / PVOfficer2026!</div>
                <div>Safety Scientist · safety@pharmavigai.com / Safety2026!</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
