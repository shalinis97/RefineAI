import { useWorkflows } from '@/hooks/useWorkflows'
import { WorkflowTable } from '@/components/workflows/WorkflowTable'
import { CheckCircle, GitBranch, Zap, Activity } from 'lucide-react'

export function Workflows() {
  const { data: workflows, isLoading } = useWorkflows()

  const stats = {
    total: workflows?.length ?? 0,
    active: workflows?.filter((w) => w.status === 'active').length ?? 0,
    operations: workflows?.filter((w) => w.category === 'operations').length ?? 0,
    efficiency: workflows?.filter((w) => w.workflow_type === 'efficiency').length ?? 0,
  }

  return (
    <div className="space-y-5">
      {/* Summary row */}
      <div className="grid grid-cols-4 gap-4">
        {[
          { label: 'Total Workflows', value: stats.total, icon: <GitBranch className="w-4 h-4 text-accent" />, bg: 'bg-accent-subtle' },
          { label: 'Active', value: stats.active, icon: <CheckCircle className="w-4 h-4 text-success" />, bg: 'bg-success-subtle' },
          { label: 'Operations Focus', value: stats.operations, icon: <Activity className="w-4 h-4 text-warning" />, bg: 'bg-warning-subtle' },
          { label: 'Efficiency Type', value: stats.efficiency, icon: <Zap className="w-4 h-4 text-info" />, bg: 'bg-info-subtle' },
        ].map((stat, i) => (
          <div key={i} className="card p-4 flex items-center gap-3">
            <div className={`w-9 h-9 rounded-lg flex items-center justify-center ${stat.bg}`}>{stat.icon}</div>
            <div>
              <div className="text-xl font-bold text-text-primary">{stat.value}</div>
              <div className="text-xs text-text-muted">{stat.label}</div>
            </div>
          </div>
        ))}
      </div>

      <WorkflowTable workflows={workflows} isLoading={isLoading} />
    </div>
  )
}
