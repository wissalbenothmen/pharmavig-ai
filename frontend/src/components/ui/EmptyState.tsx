import { ReactNode } from 'react'

export function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon?: ReactNode
  title: string
  description?: string
  action?: ReactNode
}) {
  return (
    <div className="flex flex-col items-center justify-center text-center py-12 px-6">
      {icon && <div className="w-12 h-12 rounded-2xl bg-pharma-800 border border-pharma-700 flex items-center justify-center text-pharma-300 mb-3">{icon}</div>}
      <div className="text-sm font-semibold text-white">{title}</div>
      {description && <div className="text-xs text-pharma-300 mt-1 max-w-sm">{description}</div>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}
