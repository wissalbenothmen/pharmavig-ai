export function Sparkline({
  data,
  width = 120,
  height = 36,
  stroke = '#00d4aa',
  fill = 'currentColor',
  showArea = true,
  showDots = false,
}: {
  data: number[]
  width?: number
  height?: number
  stroke?: string
  fill?: string
  showArea?: boolean
  showDots?: boolean
}) {
  if (!data || data.length === 0) return null
  const min = Math.min(...data)
  const max = Math.max(...data)
  const range = max - min || 1
  const stepX = data.length > 1 ? width / (data.length - 1) : 0
  const pts = data.map((v, i) => {
    const x = i * stepX
    const y = height - ((v - min) / range) * (height - 4) - 2
    return [x, y] as [number, number]
  })
  const line = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ')
  const area = `${line} L ${pts[pts.length - 1][0].toFixed(1)} ${height} L 0 ${height} Z`
  return (
    <svg width={width} height={height} className="block overflow-visible" style={{ color: stroke }}>
      {showArea && <path d={area} fill={fill} opacity={0.15} />}
      <path d={line} stroke={stroke} strokeWidth={1.6} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      {showDots && pts.map((p, i) => (
        <circle key={i} cx={p[0]} cy={p[1]} r={1.6} fill={stroke} />
      ))}
      {pts.length > 0 && (
        <circle cx={pts[pts.length - 1][0]} cy={pts[pts.length - 1][1]} r={2.4} fill={stroke} className="animate-pulse-soft" />
      )}
    </svg>
  )
}
