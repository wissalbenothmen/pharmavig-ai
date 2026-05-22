import { createContext, useCallback, useContext, useState, ReactNode } from 'react'
import { CheckCircle2, AlertTriangle, Info, X } from 'lucide-react'

type ToastKind = 'success' | 'error' | 'info' | 'warning'
interface ToastMsg { id: number; message: string; kind: ToastKind }

const ToastCtx = createContext<{ push: (message: string, kind?: ToastKind) => void } | null>(null)

export function useToast() {
  const ctx = useContext(ToastCtx)
  if (!ctx) throw new Error('useToast must be used inside <ToastProvider>')
  return ctx
}

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastMsg[]>([])

  const push = useCallback((message: string, kind: ToastKind = 'success') => {
    const id = Date.now() + Math.floor(Math.random() * 1000)
    setToasts((s) => [...s, { id, message, kind }])
    setTimeout(() => setToasts((s) => s.filter((t) => t.id !== id)), 4200)
  }, [])

  const styles: Record<ToastKind, string> = {
    success: 'bg-emerald-950/95 border-emerald-700 text-emerald-100',
    error:   'bg-red-950/95     border-red-700     text-red-100',
    info:    'bg-sky-950/95     border-sky-700     text-sky-100',
    warning: 'bg-amber-950/95   border-amber-700   text-amber-100',
  }
  const icons: Record<ToastKind, ReactNode> = {
    success: <CheckCircle2 className="w-4 h-4" />,
    error:   <AlertTriangle className="w-4 h-4" />,
    info:    <Info className="w-4 h-4" />,
    warning: <AlertTriangle className="w-4 h-4" />,
  }

  return (
    <ToastCtx.Provider value={{ push }}>
      {children}
      <div className="fixed top-4 right-4 z-[9999] flex flex-col gap-2 max-w-sm">
        {toasts.map((t) => (
          <div
            key={t.id}
            className={`flex items-start gap-3 px-4 py-3 rounded-2xl shadow-card backdrop-blur-md border text-sm font-medium animate-fade-in-up ${styles[t.kind]}`}
          >
            <span className="mt-0.5">{icons[t.kind]}</span>
            <span className="flex-1">{t.message}</span>
            <button
              onClick={() => setToasts((s) => s.filter((x) => x.id !== t.id))}
              className="opacity-70 hover:opacity-100"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        ))}
      </div>
    </ToastCtx.Provider>
  )
}
