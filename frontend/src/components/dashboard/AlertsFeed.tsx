import { AlertTriangle, Info, XOctagon, Clock, CheckCircle } from 'lucide-react'
import { clsx } from 'clsx'
import type { Alert } from '@/types'

const SEVERITY_CONFIG = {
  CRITICAL: {
    icon: XOctagon,
    badgeClass: 'badge-critical',
    dotClass: 'bg-danger',
    borderClass: 'border-l-danger',
  },
  WARNING: {
    icon: AlertTriangle,
    badgeClass: 'badge-warning',
    dotClass: 'bg-warning',
    borderClass: 'border-l-warning',
  },
  INFO: {
    icon: Info,
    badgeClass: 'badge-info',
    dotClass: 'bg-info',
    borderClass: 'border-l-info',
  },
}

function AlertItem({ alert }: { alert: Alert }) {
  const config = SEVERITY_CONFIG[alert.severity]
  const Icon = config.icon

  const timeAgo = (ts: string) => {
    const diff = Date.now() - new Date(ts).getTime()
    const mins = Math.floor(diff / 60000)
    if (mins < 1) return 'Just now'
    if (mins < 60) return `${mins}m ago`
    const hrs = Math.floor(mins / 60)
    return hrs < 24 ? `${hrs}h ago` : `${Math.floor(hrs / 24)}d ago`
  }

  return (
    <div className={clsx(
      'p-3 bg-surface-2 rounded border-l-2 border border-border hover:border-border-light transition-colors',
      config.borderClass
    )}>
      <div className="flex items-start gap-2.5">
        <div className={clsx('w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0 animate-pulse-slow', config.dotClass)} />
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2 mb-1">
            <span className={config.badgeClass}>{alert.severity}</span>
            <div className="flex items-center gap-1 text-[10px] text-text-muted">
              <Clock className="w-2.5 h-2.5" />
              {timeAgo(alert.timestamp)}
            </div>
          </div>
          <p className="text-xs text-text-secondary leading-relaxed line-clamp-2">{alert.message}</p>
          {alert.source && (
            <div className="text-[10px] text-text-muted mt-1 flex items-center gap-1">
              <span className="text-accent/70">{alert.source}</span>
              {alert.sensor_id && <span>• {alert.sensor_id}</span>}
            </div>
          )}
        </div>
        {alert.resolved && (
          <CheckCircle className="w-3.5 h-3.5 text-success flex-shrink-0 mt-0.5" />
        )}
      </div>
    </div>
  )
}

function AlertSkeleton() {
  return (
    <div className="p-3 bg-surface-2 rounded border border-border animate-pulse">
      <div className="flex gap-2.5">
        <div className="w-1.5 h-1.5 rounded-full mt-1.5 bg-surface-3" />
        <div className="flex-1">
          <div className="flex justify-between mb-2">
            <div className="w-16 h-4 rounded-full bg-surface-3" />
            <div className="w-12 h-3 rounded bg-surface-3" />
          </div>
          <div className="w-full h-3 rounded bg-surface-3 mb-1" />
          <div className="w-3/4 h-3 rounded bg-surface-3" />
        </div>
      </div>
    </div>
  )
}

interface Props {
  alerts?: Alert[]
  isLoading?: boolean
}

export function AlertsFeed({ alerts, isLoading }: Props) {
  const criticalCount = alerts?.filter((a) => a.severity === 'CRITICAL' && !a.resolved).length ?? 0

  return (
    <div className="card h-full flex flex-col">
      <div className="px-4 py-3.5 border-b border-border flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold text-text-primary">Live Alerts</h3>
          <p className="text-[11px] text-text-muted">Real-time safety & ops feed</p>
        </div>
        {criticalCount > 0 && (
          <div className="badge-critical animate-pulse-slow">{criticalCount} CRITICAL</div>
        )}
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {isLoading ? (
          Array(6).fill(0).map((_, i) => <AlertSkeleton key={i} />)
        ) : !alerts?.length ? (
          <div className="text-center py-12 text-text-muted">
            <CheckCircle className="w-8 h-8 mx-auto mb-2 text-success" />
            <div className="text-sm">No active alerts</div>
          </div>
        ) : (
          alerts.map((alert) => <AlertItem key={alert.id} alert={alert} />)
        )}
      </div>
    </div>
  )
}
