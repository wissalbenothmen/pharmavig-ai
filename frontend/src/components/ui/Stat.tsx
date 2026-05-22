import { ReactNode } from 'react'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'
import { Card } from './Card'
import { Sparkline } from './Sparkline'

export function Stat({
  label,
  value,
  icon,
  trend,
  trendLabel,
  sparkline,
  tone = 'brand',
}: {
  label: string
  value: ReactNode
  icon?: ReactNode
  trend?: number
  trendLabel?: string
  sparkline?: number[]
  tone?: 'brand' | 'danger' | 'warning' | 'sky' | 'indigo' | 'violet'
}) {
  const iconBg: Record<string, string> = {
    brand:   'bg-brand-500/15  text-brand-300',
    danger:  'bg-red-500/15    text-red-300',
    warning: 'bg-amber-500/15  text-amber-300',
    sky:     'bg-sky-500/15    text-sky-300',
    indigo:  'bg-indigo-500/15 text-indigo-300',
    violet:  'bg-violet-500/15 text-violet-300',
  }
  const sparkStroke: Record<string, string> = {
    brand:   '#00d4aa',
    danger:  '#ef4444',
    warning: '#f59e0b',
    sky:     '#38bdf8',
    indigo:  '#818cf8',
    violet:  '#a78bfa',
  }
  const trendTone = trend === undefined ? 'text-pharma-300' : trend > 0 ? 'text-emerald-400' : trend < 0 ? 'text-red-400' : 'text-pharma-300'
  const TrendIcon = trend === undefined ? Minus : trend > 0 ? TrendingUp : trend < 0 ? TrendingDown : Minus

  return (
    <Card accent={tone}>
      <div className="p-5">
        <div className="flex items-start justify-between mb-3">
          <div>
            <div className="text-xs uppercase tracking-wider text-pharma-300 font-medium">{label}</div>
            <div className="text-3xl font-extrabold text-white mt-1.5 tabular-nums">{value}</div>
          </div>
          {icon && (
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${iconBg[tone]}`}>
              {icon}
            </div>
          )}
        </div>
        <div className="flex items-end justify-between gap-3">
          <div className={`flex items-center gap-1 text-xs font-medium ${trendTone}`}>
            <TrendIcon className="w-3.5 h-3.5" />
            {trend !== undefined ? `${trend > 0 ? '+' : ''}${trend.toFixed(1)}%` : '—'}
            <span className="text-pharma-300 ml-1">{trendLabel}</span>
          </div>
          {sparkline && sparkline.length > 1 && (
            <Sparkline data={sparkline} width={88} height={28} stroke={sparkStroke[tone]} />
          )}
        </div>
      </div>
    </Card>
  )
}
