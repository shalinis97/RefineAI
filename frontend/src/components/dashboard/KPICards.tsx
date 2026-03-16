import { TrendingUp, TrendingDown, Minus, AlertTriangle, Zap, Settings, Shield, Factory, Leaf, DollarSign } from 'lucide-react'
import { clsx } from 'clsx'
import type { DashboardKPIs } from '@/types'

interface KPICardProps {
  title: string
  value: string | number
  unit?: string
  trend?: 'up' | 'down' | 'stable'
  trendPositive?: boolean  // true = up is good, false = up is bad
  icon: React.ReactNode
  iconBg: string
  change?: string
  subtext?: string
}

function KPICard({ title, value, unit, trend, trendPositive = true, icon, iconBg, change, subtext }: KPICardProps) {
  const isGoodTrend = trend === 'stable' ? null : (trendPositive ? trend === 'up' : trend === 'down')

  return (
    <div className="card card-hover p-5 flex flex-col gap-3 animate-slide-up">
      <div className="flex items-start justify-between">
        <div className={clsx('w-10 h-10 rounded-lg flex items-center justify-center', iconBg)}>
          {icon}
        </div>
        {trend && trend !== 'stable' && (
          <div className={clsx(
            'flex items-center gap-1 text-xs font-medium px-2 py-0.5 rounded-full',
            isGoodTrend === true ? 'text-success bg-success-subtle' :
            isGoodTrend === false ? 'text-danger bg-danger-subtle' :
            'text-text-muted bg-surface-2'
          )}>
            {trend === 'up' ? <TrendingUp className="w-3 h-3" /> :
             trend === 'down' ? <TrendingDown className="w-3 h-3" /> :
             <Minus className="w-3 h-3" />}
            {change}
          </div>
        )}
      </div>

      <div>
        <div className="flex items-baseline gap-1.5">
          <span className="text-2xl font-bold text-text-primary">{value}</span>
          {unit && <span className="text-sm text-text-muted">{unit}</span>}
        </div>
        <div className="text-xs font-medium text-text-secondary mt-0.5">{title}</div>
        {subtext && <div className="text-[11px] text-text-muted mt-1">{subtext}</div>}
      </div>
    </div>
  )
}

// Skeleton loader
function KPICardSkeleton() {
  return (
    <div className="card p-5 animate-pulse">
      <div className="flex items-start justify-between mb-3">
        <div className="w-10 h-10 rounded-lg bg-surface-3" />
        <div className="w-16 h-5 rounded-full bg-surface-3" />
      </div>
      <div className="w-24 h-7 rounded bg-surface-3 mb-1.5" />
      <div className="w-32 h-3 rounded bg-surface-3" />
    </div>
  )
}

interface Props {
  data?: DashboardKPIs
  isLoading?: boolean
}

export function KPICards({ data, isLoading }: Props) {
  if (isLoading || !data) {
    return (
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
        {Array(4).fill(0).map((_, i) => <KPICardSkeleton key={i} />)}
      </div>
    )
  }

  const cards: KPICardProps[] = [
    {
      title: 'Active Alerts Today',
      value: data.active_alerts_today,
      unit: data.critical_alerts > 0 ? `(${data.critical_alerts} CRITICAL)` : undefined,
      trend: data.trends.active_alerts_today as 'up' | 'down' | 'stable',
      trendPositive: false,
      icon: <AlertTriangle className="w-5 h-5 text-warning" />,
      iconBg: 'bg-warning-subtle',
      change: '↓12% vs yesterday',
      subtext: 'AI resolved 4 alerts automatically',
    },
    {
      title: 'Energy Efficiency',
      value: data.energy_efficiency_pct,
      unit: '%',
      trend: data.trends.energy_efficiency_pct as 'up' | 'down' | 'stable',
      trendPositive: true,
      icon: <Zap className="w-5 h-5 text-warning" />,
      iconBg: 'bg-warning-subtle',
      change: '+2.1% vs last week',
      subtext: `$${(data.predictive_maintenance_savings_usd / 1000).toFixed(0)}K saved this month`,
    },
    {
      title: 'Equipment Health',
      value: data.equipment_health_avg,
      unit: '/100',
      trend: data.trends.equipment_health_avg as 'up' | 'down' | 'stable',
      trendPositive: true,
      icon: <Settings className="w-5 h-5 text-accent" />,
      iconBg: 'bg-accent-subtle',
      change: 'Stable',
      subtext: '1 unit in warning state',
    },
    {
      title: 'Compliance Score',
      value: data.compliance_score,
      unit: '%',
      trend: data.trends.compliance_score as 'up' | 'down' | 'stable',
      trendPositive: true,
      icon: <Shield className="w-5 h-5 text-success" />,
      iconBg: 'bg-success-subtle',
      change: '+0.3% this week',
      subtext: 'CPCB + OSHA PSM compliant',
    },
  ]

  return (
    <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
      {cards.map((card, i) => <KPICard key={i} {...card} />)}
    </div>
  )
}
