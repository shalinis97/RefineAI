// ── API Response Types ────────────────────────────────────────────────────────

export interface WorkflowDecision {
  id: string
  description: string
  type: 'digital' | 'physical'
  frequency: string
  confidence: number
}

export interface Workflow {
  id: number
  name: string
  category: 'operations' | 'infrastructure' | 'business' | 'customer' | 'sustainability'
  workflow_type: 'execution' | 'efficiency' | 'exception' | 'expansion'
  status: 'active' | 'paused' | 'error' | 'running'
  description?: string
  ai_implementation_notes?: string
  data_sources?: string[]
  metrics?: Record<string, number | string>
  decisions?: WorkflowDecision[]
  last_run?: string
  created_at: string
  updated_at: string
}

export interface Alert {
  id: number
  severity: 'CRITICAL' | 'WARNING' | 'INFO'
  message: string
  source?: string
  workflow_id?: number
  sensor_id?: string
  resolved: boolean
  resolved_at?: string
  timestamp: string
}

export interface AgentRecommendation {
  priority: 'immediate' | 'high' | 'medium' | 'low'
  action: string
  estimated_impact?: string
  timeline?: string
}

export interface AgentResponse {
  agent_name: string
  analysis: string
  recommendations: AgentRecommendation[]
  confidence_score: number
  decision_type: 'digital' | 'physical' | 'hybrid'
  workflow_category: string
  raw_data?: Record<string, unknown>
  execution_time_ms: number
  is_demo_mode: boolean
}

export interface OrchestrateResponse {
  routed_to: string
  routing_reason: string
  response: AgentResponse
}

export interface SensorDataPoint {
  timestamp: string
  temperature: number
  pressure: number
  flow_rate: number
  h2s_ppm: number
  energy_mw: number
  equipment_health: number
}

export interface SensorDataResponse {
  data_points: SensorDataPoint[]
  anomaly_count: number
  last_updated: string
}

export interface DashboardKPIs {
  active_alerts_today: number
  critical_alerts: number
  energy_efficiency_pct: number
  equipment_health_avg: number
  compliance_score: number
  throughput_barrels_day: number
  co2_reduction_tons_month: number
  predictive_maintenance_savings_usd: number
  trends: Record<string, 'up' | 'down' | 'stable'>
}

export interface EnergyTrendPoint {
  date: string
  consumption_mw: number
  baseline_mw: number
  savings_pct: number
}

export interface AlertFrequency {
  alert_type: string
  count: number
  color: string
}

export interface EquipmentHealthItem {
  equipment_id: string
  name: string
  health_score: number
  status: 'good' | 'warning' | 'critical'
  last_maintenance: string
}

export interface AgentUsageStat {
  agent: string
  executions: number
  avg_confidence: number
}

export interface AnalyticsDashboard {
  energy_trend: EnergyTrendPoint[]
  alert_frequency: AlertFrequency[]
  equipment_health: EquipmentHealthItem[]
  agent_usage: AgentUsageStat[]
}

export interface ReportSection {
  title: string
  content: string
  subsections?: ReportSection[]
}

export interface Report {
  report_type: string
  title: string
  sections: ReportSection[]
  generated_at: string
}

// ── UI Types ──────────────────────────────────────────────────────────────────

export type AgentType = 'safety' | 'maintenance' | 'energy' | 'compliance' | 'supervisor'

export interface AgentInfo {
  id: AgentType
  name: string
  description: string
  icon: string
  color: string
  capabilities: string[]
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  agent?: string
  response?: AgentResponse
  timestamp: Date
  isLoading?: boolean
}
