import { CheckCircle, AlertTriangle, XCircle, RefreshCw, Activity } from 'lucide-react'
import { clsx } from 'clsx'
import type { Workflow } from '@/types'

const STATUS_CONFIG = {
  active: { icon: CheckCircle, color: 'text-success', bg: 'bg-success-subtle', dot: 'bg-success', label: 'Active' },
  running: { icon: RefreshCw, color: 'text-accent', bg: 'bg-accent-subtle', dot: 'bg-accent', label: 'Running' },
  paused: { icon: AlertTriangle, color: 'text-warning', bg: 'bg-warning-subtle', dot: 'bg-warning', label: 'Paused' },
  error: { icon: XCircle, color: 'text-danger', bg: 'bg-danger-subtle', dot: 'bg-danger', label: 'Error' },
}

const CATEGORY_COLORS: Record<string, string> = {
  operations: 'text-warning border-warning/20 bg-warning-subtle',
  infrastructure: 'text-accent border-accent/20 bg-accent-subtle',
  business: 'text-info border-info/20 bg-info-subtle',
  customer: 'text-success border-success/20 bg-success-subtle',
  sustainability: 'text-emerald-400 border-emerald-400/20 bg-emerald-400/10',
}

function WorkflowChip({ workflow }: { workflow: Workflow }) {
  const status = STATUS_CONFIG[workflow.status] ?? STATUS_CONFIG.active
  const StatusIcon = status.icon

  return (
    <div className={clsx(
      'p-3 bg-surface-2 rounded border border-border hover:border-border-light transition-all cursor-pointer group'
    )}>
      <div className="flex items-start justify-between mb-2">
        <div className={clsx('w-1.5 h-1.5 rounded-full mt-0.5 flex-shrink-0', status.dot,
          workflow.status === 'running' ? 'animate-pulse' : ''
        )} />
        <StatusIcon className={clsx('w-3.5 h-3.5', status.color)} />
      </div>
      <div className="text-xs font-medium text-text-primary leading-tight mb-1.5 group-hover:text-accent transition-colors">
        {workflow.name}
      </div>
      <div className="flex items-center gap-1.5">
        <span className={clsx('text-[10px] font-medium px-1.5 py-0.5 rounded border', CATEGORY_COLORS[workflow.category])}>
          {workflow.category}
        </span>
        <span className="text-[10px] text-text-muted capitalize">{workflow.workflow_type}</span>
      </div>
    </div>
  )
}

function WorkflowChipSkeleton() {
  return (
    <div className="p-3 bg-surface-2 rounded border border-border animate-pulse">
      <div className="w-1.5 h-1.5 rounded-full bg-surface-3 mb-2" />
      <div className="w-full h-3 rounded bg-surface-3 mb-1.5" />
      <div className="w-3/4 h-3 rounded bg-surface-3 mb-2" />
      <div className="w-16 h-4 rounded bg-surface-3" />
    </div>
  )
}

interface Props {
  workflows?: Workflow[]
  isLoading?: boolean
}

export function WorkflowStatus({ workflows, isLoading }: Props) {
  const activeCount = workflows?.filter((w) => w.status === 'active').length ?? 0

  return (
    <div className="card">
      <div className="px-4 py-3.5 border-b border-border flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Activity className="w-4 h-4 text-accent" />
          <div>
            <h3 className="text-sm font-semibold text-text-primary">AI Workflow Status</h3>
            <p className="text-[11px] text-text-muted">{activeCount}/10 workflows active</p>
          </div>
        </div>
      </div>

      <div className="p-4 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
        {isLoading
          ? Array(10).fill(0).map((_, i) => <WorkflowChipSkeleton key={i} />)
          : workflows?.map((wf) => <WorkflowChip key={wf.id} workflow={wf} />)
        }
      </div>
    </div>
  )
}
