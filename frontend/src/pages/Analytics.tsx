import { useQuery } from '@tanstack/react-query'
import {
  AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { fetchFullAnalytics } from '@/lib/api'
import { clsx } from 'clsx'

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

const HEALTH_COLORS: Record<string, string> = {
  good: '#22c55e',
  warning: '#f59e0b',
  critical: '#ef4444',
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
    return (
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {Array(4).fill(0).map((_, i) => <SkeletonChart key={i} height={220} />)}
      </div>
    )
  }

  const AGENT_COLORS = ['#3b82f6', '#f59e0b', '#22c55e', '#8b5cf6']

  return (
    <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
      {/* Energy Trend */}
      <ChartCard
        title="Energy Consumption Trend"
        subtitle="30-day consumption vs AI-optimized baseline (MW)"
      >
        <ResponsiveContainer width="100%" height={220}>
          <AreaChart data={data?.energy_trend ?? []} margin={{ top: 5, right: 5, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="baseline" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#64748b" stopOpacity={0.2} />
                <stop offset="95%" stopColor="#64748b" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="consumption" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#2e3248" vertical={false} />
            <XAxis dataKey="date" tick={{ fill: '#64748b', fontSize: 9 }} tickLine={false} axisLine={false}
              tickFormatter={(v) => v.slice(5)} interval={4} />
            <YAxis tick={{ fill: '#64748b', fontSize: 9 }} tickLine={false} axisLine={false} />
            <Tooltip content={<CustomTooltip />} />
            <Legend wrapperStyle={{ fontSize: '11px', color: '#94a3b8' }} />
            <Area type="monotone" dataKey="baseline_mw" name="Baseline (MW)" stroke="#64748b"
              strokeWidth={1.5} fill="url(#baseline)" strokeDasharray="4 4" />
            <Area type="monotone" dataKey="consumption_mw" name="Actual (MW)" stroke="#3b82f6"
              strokeWidth={2} fill="url(#consumption)" />
          </AreaChart>
        </ResponsiveContainer>
      </ChartCard>

      {/* Alert Frequency */}
      <ChartCard
        title="Alert Frequency by Type"
        subtitle="Last 30 days • AI-classified incidents"
      >
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data?.alert_frequency ?? []} margin={{ top: 5, right: 5, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#2e3248" vertical={false} />
            <XAxis dataKey="alert_type" tick={{ fill: '#64748b', fontSize: 9 }} tickLine={false} axisLine={false}
              tickFormatter={(v) => v.split(' ')[0]} />
            <YAxis tick={{ fill: '#64748b', fontSize: 9 }} tickLine={false} axisLine={false} />
            <Tooltip content={<CustomTooltip />} />
            <Bar dataKey="count" name="Count" radius={[4, 4, 0, 0]}>
              {data?.alert_frequency?.map((entry, i) => (
                <Cell key={i} fill={entry.color} fillOpacity={0.85} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      {/* Equipment Health Heatmap */}
      <ChartCard
        title="Equipment Health Matrix"
        subtitle="Current health scores across all refinery units"
      >
        <div className="grid grid-cols-4 gap-2">
          {data?.equipment_health?.map((eq) => (
            <div key={eq.equipment_id}
              className={clsx(
                'p-2.5 rounded border text-center',
                eq.status === 'good' ? 'bg-success-subtle border-success/20' :
                eq.status === 'warning' ? 'bg-warning-subtle border-warning/20' :
                'bg-danger-subtle border-danger/20'
              )}
            >
              <div className="text-lg font-bold" style={{ color: HEALTH_COLORS[eq.status] }}>
                {eq.health_score.toFixed(0)}
              </div>
              <div className="text-[10px] text-text-muted leading-tight mt-0.5">{eq.equipment_id}</div>
              <div className="text-[9px] text-text-muted mt-0.5">{eq.last_maintenance}</div>
            </div>
          ))}
        </div>
      </ChartCard>

      {/* Agent Usage Pie */}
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
