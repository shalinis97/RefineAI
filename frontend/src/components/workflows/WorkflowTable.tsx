import { useState } from 'react'
import { CheckCircle, AlertTriangle, XCircle, RefreshCw, ChevronRight, ChevronDown } from 'lucide-react'
import { clsx } from 'clsx'
import type { Workflow } from '@/types'
import { WorkflowDetail } from './WorkflowDetail'

const STATUS_CONFIG = {
  active: { icon: CheckCircle, color: 'text-success', label: 'Active', dot: 'bg-success' },
  running: { icon: RefreshCw, color: 'text-accent', label: 'Running', dot: 'bg-accent' },
  paused: { icon: AlertTriangle, color: 'text-warning', label: 'Paused', dot: 'bg-warning' },
  error: { icon: XCircle, color: 'text-danger', label: 'Error', dot: 'bg-danger' },
}

const CATEGORY_BADGE: Record<string, string> = {
  operations: 'badge-warning',
  infrastructure: 'text-accent border border-accent/20 bg-accent-subtle text-xs font-semibold px-2 py-0.5 rounded-full',
  business: 'badge-info',
  customer: 'badge-success',
  sustainability: 'text-emerald-400 border border-emerald-400/20 bg-emerald-400/10 text-xs font-semibold px-2 py-0.5 rounded-full',
}

const TYPE_BADGE: Record<string, string> = {
  execution: 'text-[10px] px-1.5 py-0.5 rounded bg-surface-3 border border-border text-text-muted',
  efficiency: 'text-[10px] px-1.5 py-0.5 rounded bg-accent-subtle border border-accent/20 text-accent',
  exception: 'text-[10px] px-1.5 py-0.5 rounded bg-danger-subtle border border-danger/20 text-danger',
  expansion: 'text-[10px] px-1.5 py-0.5 rounded bg-success-subtle border border-success/20 text-success',
}

function formatDate(ts?: string) {
  if (!ts) return '—'
  const d = new Date(ts)
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

function SkeletonRow() {
  return (
    <tr className="border-t border-border animate-pulse">
      {Array(6).fill(0).map((_, i) => (
        <td key={i} className="px-4 py-3">
          <div className="h-4 bg-surface-3 rounded w-full" />
        </td>
      ))}
    </tr>
  )
}

interface Props {
  workflows?: Workflow[]
  isLoading?: boolean
}

export function WorkflowTable({ workflows, isLoading }: Props) {
  const [expandedId, setExpandedId] = useState<number | null>(null)

  const toggleExpand = (id: number) => {
    setExpandedId(expandedId === id ? null : id)
  }

  return (
    <div className="card overflow-hidden">
      <div className="px-5 py-4 border-b border-border">
        <h3 className="text-sm font-semibold text-text-primary">All 10 AI Workflows</h3>
        <p className="text-xs text-text-muted mt-0.5">Click any row to expand full detail, metrics, and AI implementation notes</p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-border">
              {['#', 'Workflow Name', 'Category', 'Type', 'Status', 'Last Run', ''].map((h) => (
                <th key={h} className="px-4 py-3 text-left text-[11px] font-semibold text-text-muted uppercase tracking-wider">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {isLoading
              ? Array(10).fill(0).map((_, i) => <SkeletonRow key={i} />)
              : workflows?.map((wf) => {
                  const status = STATUS_CONFIG[wf.status] ?? STATUS_CONFIG.active
                  const StatusIcon = status.icon
                  const isExpanded = expandedId === wf.id

                  return (
                    <>
                      <tr
                        key={wf.id}
                        className={clsx(
                          'border-t border-border cursor-pointer transition-colors hover:bg-surface-2',
                          isExpanded && 'bg-surface-2'
                        )}
                        onClick={() => toggleExpand(wf.id)}
                      >
                        <td className="px-4 py-3.5 text-xs text-text-muted">{wf.id}</td>
                        <td className="px-4 py-3.5">
                          <div className="text-sm font-medium text-text-primary">{wf.name}</div>
                          {wf.description && (
                            <div className="text-[11px] text-text-muted mt-0.5 line-clamp-1">{wf.description}</div>
                          )}
                        </td>
                        <td className="px-4 py-3.5">
                          <span className={clsx(CATEGORY_BADGE[wf.category], 'capitalize')}>
                            {wf.category}
                          </span>
                        </td>
                        <td className="px-4 py-3.5">
                          <span className={clsx(TYPE_BADGE[wf.workflow_type], 'capitalize')}>
                            {wf.workflow_type}
                          </span>
                        </td>
                        <td className="px-4 py-3.5">
                          <div className="flex items-center gap-2">
                            <div className={clsx('w-1.5 h-1.5 rounded-full', status.dot,
                              wf.status === 'running' ? 'animate-pulse' : '')} />
                            <StatusIcon className={clsx('w-3.5 h-3.5', status.color)} />
                            <span className={clsx('text-xs', status.color)}>{status.label}</span>
                          </div>
                        </td>
                        <td className="px-4 py-3.5 text-xs text-text-muted whitespace-nowrap">
                          {formatDate(wf.last_run)}
                        </td>
                        <td className="px-4 py-3.5">
                          {isExpanded
                            ? <ChevronDown className="w-4 h-4 text-accent" />
                            : <ChevronRight className="w-4 h-4 text-text-muted" />
                          }
                        </td>
                      </tr>

                      {isExpanded && (
                        <tr key={`detail-${wf.id}`} className="border-t border-border">
                          <td colSpan={7} className="px-4 py-4 bg-surface-2">
                            <WorkflowDetail workflow={wf} />
                          </td>
                        </tr>
                      )}
                    </>
                  )
                })
            }
          </tbody>
        </table>
      </div>
    </div>
  )
}
