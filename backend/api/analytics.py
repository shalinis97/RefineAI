"""
Analytics API — dashboard KPIs, sensor data, energy trends, equipment health.
"""
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from models.database import get_db, AgentExecution
from models.schemas import DashboardKPIs, SensorDataResponse, AnalyticsDashboard
from services.simulation_service import SimulationService

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

_sim = SimulationService()


def _get_agent_usage_stats(db: Session):
    """Query AgentExecution table for real per-agent execution counts and avg confidence."""
    from models.schemas import AgentUsageStat

    rows = db.query(
        AgentExecution.agent_name,
        func.count(AgentExecution.id).label("executions"),
    ).group_by(AgentExecution.agent_name).all()

    if not rows:
        return []

    # Compute avg confidence per agent from response_json in Python
    confidence_map: dict = {}
    executions = db.query(
        AgentExecution.agent_name,
        AgentExecution.response_json
    ).all()
    for agent_name, resp in executions:
        if resp and isinstance(resp, dict):
            score = resp.get("confidence_score")
            if score is not None:
                confidence_map.setdefault(agent_name, []).append(float(score))

    stats = []
    for row in rows:
        scores = confidence_map.get(row.agent_name, [])
        avg_conf = round(sum(scores) / len(scores), 3) if scores else 0.0
        stats.append(AgentUsageStat(
            agent=row.agent_name,
            executions=row.executions,
            avg_confidence=avg_conf,
        ))

    # Sort by executions descending
    stats.sort(key=lambda s: s.executions, reverse=True)
    return stats


@router.get("/dashboard", response_model=DashboardKPIs)
def get_dashboard_kpis(db: Session = Depends(get_db)):
    """Live KPI metrics for the main dashboard."""
    from services.workflow_service import WorkflowService
    svc = WorkflowService()
    kpis = _sim.get_dashboard_kpis()

    # Enrich with real DB data
    alerts_today = svc.get_alerts_today(db)
    kpis["active_alerts_today"] = len(alerts_today)
    kpis["critical_alerts"] = sum(1 for a in alerts_today if a.severity == "CRITICAL")
    return DashboardKPIs(**kpis)


@router.get("/sensors", response_model=SensorDataResponse)
def get_sensor_data():
    """
    Returns last-24-hour sensor time series (48 data points, 30-min intervals).
    Auto-refreshes on each call with realistic variation.
    """
    data_points = _sim.get_time_series(hours=24, points=48)
    anomaly_count = sum(
        1 for p in data_points
        if p.temperature > 395 or p.pressure > 55 or p.h2s_ppm > 25
    )
    return SensorDataResponse(
        data_points=data_points,
        anomaly_count=anomaly_count,
        last_updated=datetime.utcnow(),
    )


@router.get("/full", response_model=AnalyticsDashboard)
def get_full_analytics(db: Session = Depends(get_db)):
    """Full analytics data for the Analytics page."""
    energy_raw = _sim.get_energy_trend(days=30)
    alert_freq_raw = _sim.get_alert_frequency()
    equipment_raw = _sim.get_equipment_health()

    from models.schemas import EnergyTrendPoint, AlertFrequency, EquipmentHealthItem
    return AnalyticsDashboard(
        energy_trend=[EnergyTrendPoint(**e) for e in energy_raw],
        alert_frequency=[AlertFrequency(**a) for a in alert_freq_raw],
        equipment_health=[EquipmentHealthItem(**e) for e in equipment_raw],
        agent_usage=_get_agent_usage_stats(db),
    )
