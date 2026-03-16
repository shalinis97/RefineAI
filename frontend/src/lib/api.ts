import axios from 'axios'
import type {
  Workflow, Alert, AgentResponse, OrchestrateResponse,
  SensorDataResponse, DashboardKPIs, AnalyticsDashboard, Report, AgentType
} from '@/types'

const api = axios.create({
  baseURL: '/api',
  timeout: 30_000,
  headers: { 'Content-Type': 'application/json' },
})

// Interceptor for error toasts
api.interceptors.response.use(
  (res) => res,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'API Error'
    console.error('[RefineAI API]', message)
    return Promise.reject(error)
  }
)

// ── Analytics ─────────────────────────────────────────────────────────────────

export const fetchDashboardKPIs = (): Promise<DashboardKPIs> =>
  api.get('/analytics/dashboard').then((r) => r.data)

export const fetchSensorData = (): Promise<SensorDataResponse> =>
  api.get('/analytics/sensors').then((r) => r.data)

export const fetchFullAnalytics = (): Promise<AnalyticsDashboard> =>
  api.get('/analytics/full').then((r) => r.data)

// ── Workflows ─────────────────────────────────────────────────────────────────

export const fetchWorkflows = (): Promise<Workflow[]> =>
  api.get('/workflows').then((r) => r.data)

export const fetchWorkflow = (id: number): Promise<Workflow> =>
  api.get(`/workflows/${id}`).then((r) => r.data)

export const fetchWorkflowAlerts = (id: number): Promise<Alert[]> =>
  api.get(`/workflows/${id}/alerts`).then((r) => r.data)

export const fetchRecentAlerts = (limit = 20): Promise<Alert[]> =>
  api.get('/workflows/alerts/recent', { params: { limit } }).then((r) => r.data)

// ── Agents ────────────────────────────────────────────────────────────────────

export const queryAgent = (
  agent_type: AgentType,
  query: string,
  context: Record<string, unknown> = {}
): Promise<AgentResponse> =>
  api.post('/agents/query', { agent_type, query, context }).then((r) => r.data)

export const orchestrateAgents = (
  query: string,
  context: Record<string, unknown> = {}
): Promise<OrchestrateResponse> =>
  api.post('/agents/orchestrate', { query, context }).then((r) => r.data)

export const fetchAgentStatus = () =>
  api.get('/agents/status').then((r) => r.data)

// ── Reports ───────────────────────────────────────────────────────────────────

export const fetchLLMReport = (): Promise<Report> =>
  api.get('/reports/llm-assignment').then((r) => r.data)

export const fetchCapstoneReport = (): Promise<Report> =>
  api.get('/reports/capstone').then((r) => r.data)

export default api
