import { useQuery } from '@tanstack/react-query'
import { fetchLLMReport } from '@/lib/api'
import { ReportViewer } from '@/components/reports/ReportViewer'

export function Reports() {
  const { data: report, isLoading } = useQuery({
    queryKey: ['report-llm'],
    queryFn: fetchLLMReport,
    staleTime: Infinity,
  })

  return (
    <div className="card p-6 min-h-screen">
      <ReportViewer report={report} isLoading={isLoading} />
    </div>
  )
}
