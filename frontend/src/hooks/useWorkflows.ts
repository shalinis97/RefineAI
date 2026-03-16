import { useQuery } from '@tanstack/react-query'
import { fetchWorkflows, fetchWorkflow, fetchRecentAlerts } from '@/lib/api'

export function useWorkflows() {
  return useQuery({
    queryKey: ['workflows'],
    queryFn: fetchWorkflows,
    staleTime: 60_000,
  })
}

export function useWorkflow(id: number) {
  return useQuery({
    queryKey: ['workflow', id],
    queryFn: () => fetchWorkflow(id),
    enabled: !!id,
    staleTime: 30_000,
  })
}

export function useRecentAlerts(limit = 20) {
  return useQuery({
    queryKey: ['alerts', 'recent', limit],
    queryFn: () => fetchRecentAlerts(limit),
    staleTime: 15_000,
    refetchInterval: 15_000,
  })
}
