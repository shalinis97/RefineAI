import { Database, Cpu, GitBranch, BarChart2, Zap, Shield } from 'lucide-react'
import { clsx } from 'clsx'
import type { Workflow, WorkflowDecision } from '@/types'

function DecisionBadge({ decision }: { decision: WorkflowDecision }) {
  const isDigital = decision.type === 'digital'
  return (
    <div className={clsx(
      'p-2.5 rounded border text-xs',
      isDigital
        ? 'bg-accent-subtle border-accent/20'
        : 'bg-warning-subtle border-warning/20'
    )}>
      <div className="flex items-center justify-between mb-1">
        <span className={clsx('text-[10px] font-bold uppercase', isDigital ? 'text-accent' : 'text-warning')}>
          {decision.type}
        </span>
        <span className="text-[10px] text-text-muted">{Math.round((decision.confidence || 0) * 100)}% conf.</span>
      </div>
      <p className={clsx('text-xs', isDigital ? 'text-accent-light' : 'text-warning')}>{decision.description}</p>
      <p className="text-[10px] text-text-muted mt-1">{decision.frequency}</p>
    </div>
  )
}

interface Props {
  workflow: Workflow
}

export function WorkflowDetail({ workflow }: Props) {
  const decisions = (workflow.decisions ?? []) as WorkflowDecision[]
  const metrics = workflow.metrics ?? {}
  const dataSources = workflow.data_sources ?? []

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 animate-fade-in">
      {/* Metrics */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <BarChart2 className="w-3.5 h-3.5 text-accent" />
          <span className="text-xs font-semibold text-text-secondary uppercase tracking-wider">Performance Metrics</span>
        </div>
        <div className="space-y-1.5">
          {Object.entries(metrics).slice(0, 6).map(([key, val]) => (
            <div key={key} className="flex items-center justify-between bg-surface-3 rounded px-2.5 py-1.5">
              <span className="text-[11px] text-text-muted capitalize">{key.replace(/_/g, ' ')}</span>
              <span className="text-xs font-medium text-text-primary">{String(val)}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Decisions */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <GitBranch className="w-3.5 h-3.5 text-accent" />
          <span className="text-xs font-semibold text-text-secondary uppercase tracking-wider">AI Decisions</span>
        </div>
        <div className="space-y-1.5">
          {decisions.slice(0, 4).map((d) => (
            <DecisionBadge key={d.id} decision={d} />
          ))}
        </div>
      </div>

      {/* Data + Notes */}
      <div className="space-y-3">
        {/* Data Sources */}
        <div>
          <div className="flex items-center gap-2 mb-2">
            <Database className="w-3.5 h-3.5 text-info" />
            <span className="text-xs font-semibold text-text-secondary uppercase tracking-wider">Data Sources</span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {dataSources.map((ds) => (
              <span key={ds} className="text-[10px] text-info bg-info-subtle border border-info/20 px-2 py-0.5 rounded-full">
                {ds}
              </span>
            ))}
          </div>
        </div>

        {/* AI Notes */}
        {workflow.ai_implementation_notes && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <Cpu className="w-3.5 h-3.5 text-accent" />
              <span className="text-xs font-semibold text-text-secondary uppercase tracking-wider">AI Implementation</span>
            </div>
            <p className="text-xs text-text-secondary leading-relaxed bg-surface-3 rounded p-2.5 border border-border">
              {workflow.ai_implementation_notes}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
