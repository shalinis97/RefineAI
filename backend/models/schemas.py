"""
Pydantic v2 schemas for request/response validation in RefineAI.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field, ConfigDict


# ── Workflow Schemas ──────────────────────────────────────────────────────────

class WorkflowMetrics(BaseModel):
    key_metric: str
    current_value: Optional[float] = None
    target_value: Optional[float] = None
    unit: str = ""
    trend: Literal["up", "down", "stable"] = "stable"
    improvement_pct: Optional[float] = None


class WorkflowDecision(BaseModel):
    decision_id: str
    description: str
    decision_type: Literal["digital", "physical"]
    frequency: str
    data_required: List[str]
    ai_confidence: float = Field(ge=0.0, le=1.0)


class WorkflowSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    workflow_type: str
    status: str
    description: Optional[str] = None
    ai_implementation_notes: Optional[str] = None
    data_sources: Optional[List[str]] = None
    metrics: Optional[Dict[str, Any]] = None
    decisions: Optional[List[Dict[str, Any]]] = None
    last_run: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


# ── Alert Schemas ─────────────────────────────────────────────────────────────

class AlertSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    severity: str
    message: str
    source: Optional[str] = None
    workflow_id: Optional[int] = None
    sensor_id: Optional[str] = None
    resolved: bool
    resolved_at: Optional[datetime] = None
    timestamp: datetime


class AlertCreate(BaseModel):
    severity: Literal["CRITICAL", "WARNING", "INFO"]
    message: str
    source: Optional[str] = None
    workflow_id: Optional[int] = None
    sensor_id: Optional[str] = None


# ── Agent Schemas ─────────────────────────────────────────────────────────────

class AgentQueryRequest(BaseModel):
    agent_type: Literal["safety", "maintenance", "energy", "compliance", "supervisor"]
    query: str = Field(min_length=3, max_length=2000)
    context: Optional[Dict[str, Any]] = Field(default_factory=dict)


class AgentRecommendation(BaseModel):
    priority: Literal["immediate", "high", "medium", "low"]
    action: str
    estimated_impact: Optional[str] = None
    timeline: Optional[str] = None


class AgentQueryResponse(BaseModel):
    agent_name: str
    analysis: str
    recommendations: List[AgentRecommendation]
    confidence_score: float = Field(ge=0.0, le=1.0)
    decision_type: Literal["digital", "physical", "hybrid"]
    workflow_category: str
    raw_data: Optional[Dict[str, Any]] = None
    execution_time_ms: int = 0
    is_demo_mode: bool = False


class OrchestrateRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    context: Optional[Dict[str, Any]] = Field(default_factory=dict)


class OrchestrateResponse(BaseModel):
    routed_to: str
    routing_reason: str
    response: AgentQueryResponse


# ── Execution Log Schemas ─────────────────────────────────────────────────────

class AgentExecutionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    agent_name: str
    query: str
    response_json: Optional[Dict[str, Any]] = None
    execution_time_ms: Optional[int] = None
    is_demo_mode: bool
    timestamp: datetime


# ── Sensor Schemas ────────────────────────────────────────────────────────────

class SensorReadingSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sensor_id: str
    sensor_type: str
    value: float
    unit: str
    location: Optional[str] = None
    is_anomaly: bool
    timestamp: datetime


class SensorDataPoint(BaseModel):
    timestamp: str
    temperature: float
    pressure: float
    flow_rate: float
    h2s_ppm: float
    energy_mw: float
    equipment_health: float


class SensorDataResponse(BaseModel):
    data_points: List[SensorDataPoint]
    anomaly_count: int
    last_updated: datetime


# ── Dashboard / Analytics Schemas ─────────────────────────────────────────────

class DashboardKPIs(BaseModel):
    active_alerts_today: int
    critical_alerts: int
    energy_efficiency_pct: float
    equipment_health_avg: float
    compliance_score: float
    throughput_barrels_day: float
    co2_reduction_tons_month: float
    predictive_maintenance_savings_usd: float
    trends: Dict[str, str]  # metric_name -> "up"/"down"/"stable"


class EnergyTrendPoint(BaseModel):
    date: str
    consumption_mw: float
    baseline_mw: float
    savings_pct: float


class AlertFrequency(BaseModel):
    alert_type: str
    count: int
    color: str


class EquipmentHealthItem(BaseModel):
    equipment_id: str
    name: str
    health_score: float
    status: str
    last_maintenance: str


class AgentUsageStat(BaseModel):
    agent: str
    executions: int
    avg_confidence: float


class AnalyticsDashboard(BaseModel):
    energy_trend: List[EnergyTrendPoint]
    alert_frequency: List[AlertFrequency]
    equipment_health: List[EquipmentHealthItem]
    agent_usage: List[AgentUsageStat]


# ── Report Schemas ────────────────────────────────────────────────────────────

class ReportSection(BaseModel):
    title: str
    content: str
    subsections: Optional[List["ReportSection"]] = None


class ReportResponse(BaseModel):
    report_type: str
    title: str
    sections: List[ReportSection]
    generated_at: datetime
