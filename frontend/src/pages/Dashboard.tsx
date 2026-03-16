import { useQuery } from '@tanstack/react-query'
import { fetchDashboardKPIs } from '@/lib/api'
import { KPICards } from '@/components/dashboard/KPICards'
import { SensorChart } from '@/components/dashboard/SensorChart'
import { AlertsFeed } from '@/components/dashboard/AlertsFeed'
import { WorkflowStatus } from '@/components/dashboard/WorkflowStatus'
import { useRecentAlerts, useWorkflows } from '@/hooks/useWorkflows'

export function Dashboard() {
  const { data: kpis, isLoading: kpisLoading } = useQuery({
    queryKey: ['dashboard-kpis'],
    queryFn: fetchDashboardKPIs,
    staleTime: 15_000,
    refetchInterval: 15_000,
  })

  const { data: alerts, isLoading: alertsLoading } = useRecentAlerts(15)
  const { data: workflows, isLoading: workflowsLoading } = useWorkflows()

  return (
    <div className="space-y-5">
      {/* KPI Row */}
      <KPICards data={kpis} isLoading={kpisLoading} />

      {/* Middle: Chart + Workflows (left) | Alerts (right) */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <div className="xl:col-span-2 flex flex-col gap-5">
          <SensorChart />
          <WorkflowStatus workflows={workflows} isLoading={workflowsLoading} />
        </div>
        <div className="h-80 xl:h-auto">
          <AlertsFeed alerts={alerts} isLoading={alertsLoading} />
        </div>
      </div>
    </div>
  )
}
