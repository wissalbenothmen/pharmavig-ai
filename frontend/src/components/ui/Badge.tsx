import { ReactNode } from 'react'

type Tone = 'brand' | 'success' | 'warning' | 'danger' | 'info' | 'violet' | 'muted'

const toneStyles: Record<Tone, string> = {
  brand:   'bg-brand-500/15  text-brand-300  border border-brand-700/60',
  success: 'bg-emerald-500/15 text-emerald-300 border border-emerald-700/60',
  warning: 'bg-amber-500/15  text-amber-300  border border-amber-700/60',
  danger:  'bg-red-500/15    text-red-300    border border-red-700/60',
  info:    'bg-sky-500/15    text-sky-300    border border-sky-700/60',
  violet:  'bg-violet-500/15 text-violet-300 border border-violet-700/60',
  muted:   'bg-pharma-700/50 text-pharma-200 border border-pharma-600',
}

export function Badge({
  tone = 'muted',
  children,
  icon,
  className = '',
}: {
  tone?: Tone
  children: ReactNode
  icon?: ReactNode
  className?: string
}) {
  return (
    <span className={`inline-flex items-center gap-1.5 text-[11px] font-semibold tracking-wide uppercase px-2 py-0.5 rounded-full ${toneStyles[tone]} ${className}`}>
      {icon}
      {children}
    </span>
  )
}

export function AiChip({ label = 'AI', title = 'AI-generated output' }: { label?: string; title?: string }) {
  return (
    <span title={title} className="chip-ai">
      <span className="inline-block w-1.5 h-1.5 rounded-full bg-brand-400 animate-pulse-soft" />
      ✨ {label}
    </span>
  )
}
