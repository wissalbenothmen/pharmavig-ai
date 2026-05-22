import { ReactNode } from 'react'

export function Card({
  children,
  className = '',
  glow = false,
  accent,
}: {
  children: ReactNode
  className?: string
  glow?: boolean
  accent?: 'brand' | 'danger' | 'warning' | 'sky' | 'indigo' | 'violet'
}) {
  const accentBar: Record<string, string> = {
    brand:   'before:bg-gradient-to-r before:from-brand-500/0 before:via-brand-500 before:to-brand-500/0',
    danger:  'before:bg-gradient-to-r before:from-red-500/0 before:via-red-500 before:to-red-500/0',
    warning: 'before:bg-gradient-to-r before:from-amber-500/0 before:via-amber-500 before:to-amber-500/0',
    sky:     'before:bg-gradient-to-r before:from-accent-sky/0 before:via-accent-sky before:to-accent-sky/0',
    indigo:  'before:bg-gradient-to-r before:from-accent-indigo/0 before:via-accent-indigo before:to-accent-indigo/0',
    violet:  'before:bg-gradient-to-r before:from-accent-violet/0 before:via-accent-violet before:to-accent-violet/0',
  }
  return (
    <div
      className={[
        'relative card overflow-hidden',
        glow ? 'shadow-glow-brand' : '',
        accent ? `before:absolute before:top-0 before:left-0 before:h-px before:w-full ${accentBar[accent]}` : '',
        className,
      ].join(' ')}
    >
      <div className="absolute inset-0 pointer-events-none bg-mesh-card opacity-60" />
      <div className="relative">{children}</div>
    </div>
  )
}

export function CardHeader({
  title,
  subtitle,
  icon,
  action,
}: {
  title: string
  subtitle?: string
  icon?: ReactNode
  action?: ReactNode
}) {
  return (
    <div className="flex items-start justify-between px-5 pt-4 pb-3">
      <div className="flex items-center gap-3">
        {icon && (
          <div className="w-9 h-9 rounded-xl bg-pharma-800 border border-pharma-700 flex items-center justify-center text-brand-400">
            {icon}
          </div>
        )}
        <div>
          <div className="text-sm font-semibold text-white">{title}</div>
          {subtitle && <div className="text-xs text-pharma-300 mt-0.5">{subtitle}</div>}
        </div>
      </div>
      {action && <div>{action}</div>}
    </div>
  )
}

export function CardBody({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`px-5 pb-5 ${className}`}>{children}</div>
}
