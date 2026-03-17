import { useQuery } from '@tanstack/react-query'
import {
  PieChart, Pie, Cell,
  Tooltip, ResponsiveContainer
} from 'recharts'
import { fetchFullAnalytics } from '@/lib/api'

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-surface border border-border rounded-lg p-3 shadow-card text-xs">
      <p className="text-text-muted mb-1.5">{label}</p>
      {payload.map((entry: any) => (
        <div key={entry.name} className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full" style={{ background: entry.color || entry.fill }} />
          <span className="text-text-secondary">{entry.name}:</span>
          <span className="text-text-primary font-medium">{entry.value?.toFixed?.(1) ?? entry.value}</span>
        </div>
      ))}
    </div>
  )
}

function ChartCard({ title, subtitle, children }: { title: string; subtitle?: string; children: React.ReactNode }) {
  return (
    <div className="card">
      <div className="px-5 py-4 border-b border-border">
        <h3 className="text-sm font-semibold text-text-primary">{title}</h3>
        {subtitle && <p className="text-xs text-text-muted mt-0.5">{subtitle}</p>}
      </div>
      <div className="p-5">{children}</div>
    </div>
  )
}

function SkeletonChart({ height = 200 }: { height?: number }) {
  return (
    <div className="card animate-pulse">
      <div className="px-5 py-4 border-b border-border">
        <div className="h-4 bg-surface-3 rounded w-40 mb-1" />
        <div className="h-3 bg-surface-3 rounded w-56" />
      </div>
      <div className="p-5">
        <div className="bg-surface-3 rounded" style={{ height }} />
      </div>
    </div>
  )
}

export function Analytics() {
  const { data, isLoading } = useQuery({
    queryKey: ['analytics-full'],
    queryFn: fetchFullAnalytics,
    staleTime: 0,
    refetchInterval: 10_000,
  })

  if (isLoading) {
    return <SkeletonChart height={220} />
  }

  const AGENT_COLORS = ['#3b82f6', '#f59e0b', '#22c55e', '#8b5cf6']

  return (
    <div className="max-w-md">
    <ChartCard
      title="Agent Execution Distribution"
      subtitle="Live count from database — updates every 10s"
    >
      {!data?.agent_usage?.length ? (
        <div className="flex flex-col items-center justify-center h-44 text-center">
          <p className="text-sm text-text-muted">No executions yet</p>
          <p className="text-xs text-text-muted mt-1">Run a query on the Agents page to see stats here</p>
        </div>
      ) : (
        <div className="flex items-center gap-4">
          <ResponsiveContainer width={180} height={180}>
            <PieChart>
              <Pie
                data={data.agent_usage}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={80}
                paddingAngle={3}
                dataKey="executions"
                nameKey="agent"
              >
                {data.agent_usage.map((_, i) => (
                  <Cell key={i} fill={AGENT_COLORS[i % AGENT_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
            </PieChart>
          </ResponsiveContainer>
          <div className="flex-1 space-y-2">
            {data.agent_usage.map((item, i) => (
              <div key={item.agent} className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-2.5 h-2.5 rounded-full" style={{ background: AGENT_COLORS[i % AGENT_COLORS.length] }} />
                  <span className="text-xs text-text-secondary">{item.agent.replace(' Agent', '')}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs font-medium text-text-primary">{item.executions}</span>
                  <span className="text-[10px] text-text-muted">{Math.round(item.avg_confidence * 100)}% conf</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </ChartCard>
    </div>
  )
}
