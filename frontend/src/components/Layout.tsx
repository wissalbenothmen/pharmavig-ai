import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { useAuthStore } from '../store/authStore'
import api from '../api/client'
import {
  LayoutDashboard,
  FileText,
  AlertTriangle,
  BookOpen,
  BarChart2,
  Package,
  LogOut,
  Pill,
  Sparkles,
  Activity,
} from 'lucide-react'

const navItems = [
  { to: '/',           label: 'Dashboard',  icon: LayoutDashboard, exact: true, key: 'dashboard' },
  { to: '/cases',      label: 'Cases',      icon: FileText,        key: 'cases' },
  { to: '/signals',    label: 'Signals',    icon: AlertTriangle,   key: 'signals' },
  { to: '/literature', label: 'Literature', icon: BookOpen,        key: 'literature' },
  { to: '/analytics',  label: 'Analytics',  icon: BarChart2,       key: 'analytics' },
  { to: '/products',   label: 'Products',   icon: Package,         key: 'products' },
]

const roleColors: Record<string, string> = {
  pv_officer:         'bg-brand-600/20 text-brand-300 border border-brand-700/60',
  safety_scientist:   'bg-sky-600/20   text-sky-300   border border-sky-700/60',
  regulatory_affairs: 'bg-violet-600/20 text-violet-300 border border-violet-700/60',
  medical_monitor:    'bg-emerald-600/20 text-emerald-300 border border-emerald-700/60',
  qppv:               'bg-red-600/20   text-red-300   border border-red-700/60',
  db_manager:         'bg-orange-600/20 text-orange-300 border border-orange-700/60',
  lit_analyst:        'bg-cyan-600/20  text-cyan-300  border border-cyan-700/60',
  it_admin:           'bg-slate-600/20 text-slate-300 border border-slate-700/60',
}

export default function Layout() {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()
  const [badges, setBadges] = useState<Record<string, number>>({})

  useEffect(() => {
    api.get('/analytics/overview').then((r) => {
      setBadges({
        signals: r.data?.open_signals ?? 0,
        literature: r.data?.literature_pending ?? 0,
        cases: r.data?.pending_submissions ?? 0,
      })
    }).catch(() => {})
  }, [])

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="flex h-screen bg-pharma-950 relative overflow-hidden">
      {/* Aurora background */}
      <div className="pointer-events-none absolute inset-0 bg-aurora opacity-90" />

      {/* Sidebar */}
      <aside className="relative w-64 bg-pharma-900/80 backdrop-blur-xl border-r border-pharma-800 flex flex-col z-10">
        {/* Brand */}
        <div className="flex items-center gap-3 px-5 py-5 border-b border-pharma-800">
          <div className="relative">
            <div className="absolute inset-0 bg-brand-500/40 blur-md rounded-xl" />
            <div className="relative bg-gradient-to-br from-brand-400 to-accent-sky p-2 rounded-xl shadow-glow-brand">
              <Pill className="w-5 h-5 text-pharma-950" />
            </div>
          </div>
          <div>
            <div className="font-bold text-white text-sm tracking-tight">PharmaVig <span className="gradient-text">AI</span></div>
            <div className="text-[10px] text-pharma-300 tracking-[0.16em] uppercase mt-0.5">Signal Intelligence</div>
          </div>
        </div>

        {/* AI status pill */}
        <div className="px-4 pt-3">
          <div className="flex items-center justify-between gap-2 bg-gradient-to-r from-brand-500/10 to-accent-sky/10 border border-brand-700/40 rounded-xl px-3 py-2">
            <div className="flex items-center gap-2">
              <span className="inline-block w-1.5 h-1.5 rounded-full bg-brand-400 animate-pulse-soft" />
              <span className="text-[10px] uppercase tracking-wider text-brand-200 font-semibold">AI Online</span>
            </div>
            <span className="text-[10px] text-pharma-300">GPT-4o + Whisper</span>
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-3 py-4 space-y-1">
          {navItems.map((item) => {
            const badge = badges[item.key]
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.exact}
                className={({ isActive }) =>
                  `group relative flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm transition-all ${
                    isActive
                      ? 'bg-gradient-to-r from-brand-500/15 to-transparent text-brand-200 font-semibold'
                      : 'text-pharma-200 hover:bg-pharma-800/70 hover:text-white'
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    {isActive && <span className="absolute left-0 top-2 bottom-2 w-0.5 rounded-r bg-brand-400" />}
                    <item.icon className={`w-4 h-4 flex-shrink-0 ${isActive ? 'text-brand-300' : ''}`} />
                    <span className="flex-1">{item.label}</span>
                    {badge ? (
                      <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded-md ${item.key === 'signals' ? 'bg-red-500/20 text-red-300' : item.key === 'literature' ? 'bg-amber-500/20 text-amber-300' : 'bg-pharma-700 text-pharma-100'}`}>
                        {badge}
                      </span>
                    ) : null}
                  </>
                )}
              </NavLink>
            )
          })}
        </nav>

        {/* User */}
        <div className="border-t border-pharma-800 px-4 py-4">
          {user && (
            <div className="mb-3 flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-accent-sky flex items-center justify-center text-pharma-950 font-bold text-sm">
                {(user.full_name || user.email).split(' ').map((s) => s[0]).slice(0, 2).join('').toUpperCase()}
              </div>
              <div className="min-w-0 flex-1">
                <div className="text-sm font-semibold text-white truncate">{user.full_name}</div>
                <span className={`inline-block mt-0.5 text-[10px] uppercase tracking-wider font-semibold px-2 py-0.5 rounded-full ${roleColors[user.role] || 'bg-pharma-700 text-pharma-200'}`}>
                  {user.role.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
                </span>
              </div>
            </div>
          )}
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 text-xs text-pharma-200 hover:text-white border border-pharma-700 hover:border-pharma-600 hover:bg-pharma-800 px-3 py-2 rounded-xl transition-colors"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="relative flex-1 overflow-y-auto z-10">
        <Outlet />
      </main>
    </div>
  )
}
