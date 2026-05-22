import { useEffect, useState } from 'react'

export function Gauge({
  value,
  size = 200,
  thickness = 14,
  label = 'Compliance',
  sub,
}: {
  value: number // 0..100
  size?: number
  thickness?: number
  label?: string
  sub?: string
}) {
  const [animated, setAnimated] = useState(0)
  useEffect(() => {
    const start = performance.now()
    const dur = 900
    let raf = 0
    const step = (t: number) => {
      const p = Math.min(1, (t - start) / dur)
      const eased = 1 - Math.pow(1 - p, 3)
      setAnimated(value * eased)
      if (p < 1) raf = requestAnimationFrame(step)
    }
    raf = requestAnimationFrame(step)
    return () => cancelAnimationFrame(raf)
  }, [value])

  const r = (size - thickness) / 2
  const cx = size / 2
  const cy = size / 2
  // 3/4 circle: start angle -225deg, sweep 270deg
  const start = -Math.PI * 1.25
  const sweep = Math.PI * 1.5
  const end = start + sweep * (animated / 100)
  const polar = (a: number) => [cx + r * Math.cos(a), cy + r * Math.sin(a)] as [number, number]
  const arc = (a0: number, a1: number) => {
    const [x0, y0] = polar(a0)
    const [x1, y1] = polar(a1)
    const large = a1 - a0 > Math.PI ? 1 : 0
    return `M ${x0} ${y0} A ${r} ${r} 0 ${large} 1 ${x1} ${y1}`
  }
  const trackEnd = start + sweep
  const color =
    value >= 85 ? '#22c55e' :
    value >= 70 ? '#f59e0b' :
    '#ef4444'
  const stateLabel = value >= 85 ? 'On Track' : value >= 70 ? 'Warning' : 'At Risk'
  const stateBg =
    value >= 85 ? 'bg-emerald-500/15 text-emerald-300 border-emerald-700' :
    value >= 70 ? 'bg-amber-500/15 text-amber-300 border-amber-700' :
    'bg-red-500/15 text-red-300 border-red-700'

  return (
    <div className="relative inline-flex flex-col items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="rotate-0">
        <defs>
          <linearGradient id={`gauge-grad-${value}`} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%"   stopColor={color} stopOpacity="0.95" />
            <stop offset="100%" stopColor={color} stopOpacity="0.55" />
          </linearGradient>
          <filter id={`glow-${value}`}>
            <feGaussianBlur stdDeviation="2.5" />
          </filter>
        </defs>
        <path d={arc(start, trackEnd)} stroke="#1e293b" strokeWidth={thickness} fill="none" strokeLinecap="round" />
        <path
          d={arc(start, end)}
          stroke={`url(#gauge-grad-${value})`}
          strokeWidth={thickness}
          fill="none"
          strokeLinecap="round"
          filter={`url(#glow-${value})`}
        />
        <path d={arc(start, end)} stroke={color} strokeWidth={thickness} fill="none" strokeLinecap="round" />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <div className="text-[10px] tracking-[0.18em] uppercase text-pharma-300 font-medium">{label}</div>
        <div className="text-4xl font-extrabold text-white tabular-nums leading-none mt-1">
          {animated.toFixed(0)}<span className="text-2xl text-pharma-300">%</span>
        </div>
        {sub && <div className="text-[11px] text-pharma-300 mt-1.5">{sub}</div>}
        <span className={`mt-2 inline-flex items-center gap-1.5 text-[10px] uppercase font-semibold tracking-wider px-2 py-0.5 rounded-full border ${stateBg}`}>
          <span className="inline-block w-1.5 h-1.5 rounded-full animate-pulse-soft" style={{ background: color }} />
          {stateLabel}
        </span>
      </div>
    </div>
  )
}
