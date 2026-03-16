"""
Seed data for RefineAI — populates the database with all 10 workflows,
sample alerts, and initial sensor readings.
"""
from datetime import datetime, timedelta
import random
from sqlalchemy.orm import Session
from models.database import Workflow, Alert, SensorReading


WORKFLOWS = [
    {
        "name": "Real-time Safety Anomaly Detection",
        "category": "operations",
        "workflow_type": "execution",
        "status": "active",
        "description": "Continuously monitors 47 safety-critical sensors (temperature, pressure, H2S, flow) across all refinery units. Uses multivariate anomaly detection + LLM reasoning to classify events, generate alerts, and recommend immediate operator actions within 3 seconds of anomaly onset.",
        "ai_implementation_notes": "Isolation Forest baseline + Claude LLM for root cause analysis and OSHA PSM-compliant recommendations. Rolling 30-day baseline per sensor. Z-score + rate-of-change features. Feedback loop via operator accept/reject logging.",
        "data_sources": ["DCS/SCADA real-time feeds", "Process historian (30-day rolling)", "HAZOP worksheets", "Safe operating limits database", "OSHA/CPCB regulatory thresholds"],
        "metrics": {"anomaly_detection_rate": 96.3, "false_positive_rate": 7.2, "mttd_seconds": 2.8, "alert_resolution_minutes": 4.1, "alerts_prevented_per_month": 23},
        "decisions": [
            {"id": "D-SAF-001", "description": "Flag sensor anomaly with severity classification", "type": "digital", "frequency": "real-time", "confidence": 0.91},
            {"id": "D-SAF-002", "description": "Generate prioritized safety alert with root cause hypothesis", "type": "digital", "frequency": "per-event", "confidence": 0.88},
            {"id": "D-SAF-003", "description": "Recommend specific operator actions with regulatory citations", "type": "digital", "frequency": "per-alert", "confidence": 0.85},
            {"id": "D-SAF-004", "description": "Trigger emergency shutdown sequence", "type": "physical", "frequency": "rare", "confidence": 0.97},
        ],
    },
    {
        "name": "Predictive Equipment Maintenance",
        "category": "infrastructure",
        "workflow_type": "efficiency",
        "status": "active",
        "description": "Analyzes vibration spectra, bearing temperatures, oil analysis results, and operational history for 85 rotating equipment items to predict failures 14–30 days in advance. Generates work orders and optimizes maintenance scheduling to minimize production impact.",
        "ai_implementation_notes": "Gradient Boosted Trees for RUL prediction on structured equipment data. LLM generates work order narrative and parts recommendations. Maintenance schedule optimization using constraint solver. Integrated with SAP PM for work order creation.",
        "data_sources": ["Vibration monitoring system (online + portable)", "Lubrication oil analysis lab", "Bearing temperature sensors", "Process historian (equipment parameters)", "SAP PM CMMS (maintenance history)", "OEM equipment datasheets"],
        "metrics": {"mtbf_improvement_pct": 37.2, "unplanned_downtime_reduction_pct": 44.8, "maintenance_cost_savings_usd": 487000, "avg_warning_days": 21.3, "prediction_accuracy_30d": 84.1},
        "decisions": [
            {"id": "D-MNT-001", "description": "Update equipment health score (0–100) with trend indicator", "type": "digital", "frequency": "daily", "confidence": 0.87},
            {"id": "D-MNT-002", "description": "Generate and assign work order in CMMS", "type": "digital", "frequency": "weekly", "confidence": 0.85},
            {"id": "D-MNT-003", "description": "Order spare parts with lead time consideration", "type": "digital", "frequency": "as-needed", "confidence": 0.83},
            {"id": "D-MNT-004", "description": "Dispatch maintenance crew for field inspection", "type": "physical", "frequency": "per-WO", "confidence": 0.90},
        ],
    },
    {
        "name": "Energy Optimization in Distillation",
        "category": "operations",
        "workflow_type": "efficiency",
        "status": "active",
        "description": "Optimizes energy consumption across crude distillation, vacuum distillation, FCC, and HDS units through real-time analysis of reflux ratios, fired heater efficiency, heat integration opportunities, and steam system performance.",
        "ai_implementation_notes": "Pinch analysis model for heat integration (custom Python solver). LLM interprets optimization results and generates actionable DCS setpoint recommendations. Real-time closed-loop feedback from unit meters. ISO 50001 compliant KPI tracking.",
        "data_sources": ["DCS historian (reflux ratios, reboiler duties)", "Fired heater flue gas analyzers", "Steam flow meters (LP/MP/HP headers)", "Electricity MCC data", "Online product quality analyzers", "Crude assay database"],
        "metrics": {"energy_saved_pct": 10.2, "gj_per_barrel": 85.4, "annual_savings_usd": 1230000, "co2_reduction_tons_year": 9100, "fired_heater_efficiency_pct": 88.7},
        "decisions": [
            {"id": "D-ENR-001", "description": "Recommend reflux ratio adjustment for distillation columns", "type": "digital", "frequency": "hourly", "confidence": 0.89},
            {"id": "D-ENR-002", "description": "Adjust fired heater combustion air damper (DCS setpoint)", "type": "digital", "frequency": "4-hourly", "confidence": 0.87},
            {"id": "D-ENR-003", "description": "Flag steam trap failures for maintenance", "type": "digital", "frequency": "weekly", "confidence": 0.82},
            {"id": "D-ENR-004", "description": "Implement heat exchanger network reconfiguration", "type": "physical", "frequency": "per-turnaround", "confidence": 0.91},
        ],
    },
    {
        "name": "Regulatory Compliance Monitoring",
        "category": "business",
        "workflow_type": "execution",
        "status": "active",
        "description": "Continuously monitors all CEMS (Continuous Emission Monitoring Systems) data against CPCB, EPA, and OSHA regulatory thresholds. Tracks permit conditions, MOC deadlines, and generates automated quarterly compliance reports.",
        "ai_implementation_notes": "Rule engine for threshold comparison (CPCB Schedule III, EPA 40 CFR Part 60). LLM generates compliance report narratives and identifies root causes for near-exceedances. Automated OCMMS portal submission workflow. Integration with process historian for 15-min CEMS data.",
        "data_sources": ["CEMS data (SO₂, NOₓ, CO, PM, H₂S)", "Effluent treatment plant analyzers", "Stack flow meters", "MOC database", "PSM PHA records", "Meteorological station"],
        "metrics": {"compliance_score_pct": 96.2, "cems_uptime_pct": 99.1, "exceedances_last_quarter": 0, "audit_prep_hours_saved": 280, "penalty_risk_avoided_usd": 195000},
        "decisions": [
            {"id": "D-CMP-001", "description": "Flag regulatory threshold breach with penalty risk quantification", "type": "digital", "frequency": "real-time", "confidence": 0.95},
            {"id": "D-CMP-002", "description": "Generate CPCB quarterly emission compliance report", "type": "digital", "frequency": "quarterly", "confidence": 0.93},
            {"id": "D-CMP-003", "description": "Issue MOC closure deadline reminder", "type": "digital", "frequency": "weekly", "confidence": 0.98},
            {"id": "D-CMP-004", "description": "Initiate corrective action for permit violation", "type": "physical", "frequency": "per-violation", "confidence": 0.90},
        ],
    },
    {
        "name": "Crude Oil Quality Assessment",
        "category": "customer",
        "workflow_type": "execution",
        "status": "active",
        "description": "Predicts crude blend yield distribution and product quality for incoming crude parcels using near-infrared spectroscopy (NIR) data and crude assay analytics. Recommends optimal processing configuration for each crude type.",
        "ai_implementation_notes": "Multi-output regression model (XGBoost) trained on 3 years of crude assay vs. product yield data. LLM interprets results for operations team. NIR spectral features + crude metadata (API, sulfur, TAN) as inputs. Updated weekly with new lab data.",
        "data_sources": ["Crude assay database (API gravity, distillation curves, sulfur)", "NIR spectroscopy (online crude feed analyzer)", "LIMS (laboratory data)", "Product specification database", "Historical yield records"],
        "metrics": {"yield_prediction_accuracy_pct": 98.1, "crude_assessment_time_hours": 0.5, "blend_optimization_savings_usd_year": 680000, "quality_exceedances_per_month": 0.8},
        "decisions": [
            {"id": "D-CRD-001", "description": "Predict product yield distribution for incoming crude", "type": "digital", "frequency": "per-crude-parcel", "confidence": 0.92},
            {"id": "D-CRD-002", "description": "Recommend crude blend ratios for optimal yield", "type": "digital", "frequency": "daily", "confidence": 0.88},
            {"id": "D-CRD-003", "description": "Flag crude quality deviation from assay", "type": "digital", "frequency": "per-parcel", "confidence": 0.91},
        ],
    },
    {
        "name": "Supply Chain Demand Forecasting",
        "category": "business",
        "workflow_type": "expansion",
        "status": "active",
        "description": "Forecasts product demand (gasoline, diesel, jet fuel) across distribution channels 30–90 days ahead using market signals, seasonal patterns, and macroeconomic indicators. Optimizes refinery product slate and crude procurement.",
        "ai_implementation_notes": "Time series forecasting with Prophet + LSTM ensemble. LLM augments forecasts with news/market sentiment analysis. Features: historical demand, seasonal patterns, fuel price indices, industrial production index. MAPE target: <8%.",
        "data_sources": ["Historical product offtake data (3 years)", "Market price indices (Platts, ICIS)", "Macroeconomic indicators (GDP, industrial production)", "Seasonal patterns (holidays, agricultural cycles)", "Competitor refinery capacity data"],
        "metrics": {"forecast_mape_pct": 6.8, "forecast_horizon_days": 60, "inventory_reduction_pct": 18.3, "crude_procurement_savings_usd": 420000},
        "decisions": [
            {"id": "D-SCM-001", "description": "Generate 60-day product demand forecast by grade", "type": "digital", "frequency": "weekly", "confidence": 0.82},
            {"id": "D-SCM-002", "description": "Recommend crude procurement volume and timing", "type": "digital", "frequency": "monthly", "confidence": 0.80},
            {"id": "D-SCM-003", "description": "Optimize product slate vs. market demand", "type": "digital", "frequency": "weekly", "confidence": 0.84},
        ],
    },
    {
        "name": "Emergency Shutdown Prediction",
        "category": "operations",
        "workflow_type": "exception",
        "status": "active",
        "description": "Predicts imminent emergency shutdown (ESD) events 15–60 minutes in advance using multivariate sensor correlation analysis. Distinguishes genuine process upsets from nuisance trips, enabling pre-emptive corrective action.",
        "ai_implementation_notes": "Temporal Convolutional Network (TCN) on 30-second sensor windows. Multi-sensor correlation analysis. LLM provides operator-readable explanation of predicted ESD cause. Trained on 5 years of ESD event history + near-misses. Critical: false negative cost >> false positive cost.",
        "data_sources": ["DCS real-time sensor feeds (all safety instrumented systems)", "ESD cause-and-effect matrix", "Historical ESD event logs (5 years)", "Instrument failure history", "SIL-rated sensor reliability data"],
        "metrics": {"esd_prediction_accuracy_pct": 89.4, "false_positive_rate_pct": 3.8, "avg_warning_minutes": 34, "esd_events_prevented": 8, "production_loss_avoided_usd": 1840000},
        "decisions": [
            {"id": "D-ESD-001", "description": "Issue pre-ESD warning with predicted cause and timeline", "type": "digital", "frequency": "per-prediction", "confidence": 0.89},
            {"id": "D-ESD-002", "description": "Recommend corrective DCS setpoint changes to avoid ESD", "type": "digital", "frequency": "per-event", "confidence": 0.86},
            {"id": "D-ESD-003", "description": "Initiate controlled production rate reduction (pre-emptive)", "type": "physical", "frequency": "monthly", "confidence": 0.91},
        ],
    },
    {
        "name": "Workforce Safety Training Personalization",
        "category": "customer",
        "workflow_type": "efficiency",
        "status": "active",
        "description": "Personalizes safety training content and frequency for each refinery employee based on their role, incident history, competency assessment, and operational exposure. Ensures regulatory HAZMAT/PSM training compliance while reducing generic training fatigue.",
        "ai_implementation_notes": "Collaborative filtering model for training recommendation (similar to Netflix recommender). LLM generates personalized training scenarios using actual refinery P&IDs. Competency gap analysis using performance assessment scores. OSHA PSM training record compliance automated.",
        "data_sources": ["Training records (LHMS)", "Incident reports (near-misses, injuries)", "Competency assessment scores", "Employee role and shift history", "OSHA PSM training requirements matrix"],
        "metrics": {"training_completion_rate_pct": 97.3, "competency_improvement_pct": 24.1, "incident_rate_reduction_pct": 31.8, "training_hours_saved_per_employee": 12},
        "decisions": [
            {"id": "D-TRN-001", "description": "Generate personalized training schedule for each employee", "type": "digital", "frequency": "monthly", "confidence": 0.90},
            {"id": "D-TRN-002", "description": "Flag overdue mandatory training with escalation", "type": "digital", "frequency": "weekly", "confidence": 0.98},
            {"id": "D-TRN-003", "description": "Create custom training scenario based on employee's unit", "type": "digital", "frequency": "per-request", "confidence": 0.85},
        ],
    },
    {
        "name": "Carbon Emission Monitoring",
        "category": "sustainability",
        "workflow_type": "execution",
        "status": "active",
        "description": "Tracks, attributes, and reports Scope 1, 2, and 3 carbon emissions across all refinery processes. Identifies emission reduction opportunities, tracks progress against CDP/ESG targets, and automates carbon credit calculations.",
        "ai_implementation_notes": "Emission factor database (IPCC, API Compendium) + process mass balance model. LLM generates CDP questionnaire responses and ESG narrative reporting. Scope 3 attribution for traded products. Carbon credit optimization using linear programming.",
        "data_sources": ["CEMS (Scope 1 direct emissions)", "Electricity meters (Scope 2)", "Crude and product volumes for Scope 3", "IPCC/API emission factor database", "Carbon credit market prices"],
        "metrics": {"co2_reduction_tons_month": 528, "scope1_accuracy_pct": 99.2, "carbon_credits_generated": 124, "esg_report_time_days": 1.5, "emissions_vs_baseline_pct": -12.3},
        "decisions": [
            {"id": "D-CO2-001", "description": "Calculate and attribute CO₂ emissions by process unit (real-time)", "type": "digital", "frequency": "hourly", "confidence": 0.95},
            {"id": "D-CO2-002", "description": "Generate CDP/GHG Protocol compliant emission report", "type": "digital", "frequency": "quarterly", "confidence": 0.93},
            {"id": "D-CO2-003", "description": "Identify emission reduction opportunities with cost-benefit", "type": "digital", "frequency": "monthly", "confidence": 0.87},
            {"id": "D-CO2-004", "description": "Register and transfer carbon credits in national registry", "type": "physical", "frequency": "quarterly", "confidence": 0.92},
        ],
    },
    {
        "name": "Refinery Throughput Optimization",
        "category": "operations",
        "workflow_type": "expansion",
        "status": "active",
        "description": "Optimizes crude throughput across all process units using a refinery-wide linear programming model updated in real-time. Identifies bottlenecks, balances utility constraints, and maximizes gross refinery margin per barrel.",
        "ai_implementation_notes": "MILP (Mixed Integer Linear Programming) for production planning. LLM translates optimal LP solution to operator-friendly shift briefing. Real-time constraint updates from DCS (actual vs. design capacity). Crude-product price optimization for margin maximization.",
        "data_sources": ["Unit throughput meters (all process units)", "Crude-product price indices", "Utility balance (H₂, steam, electricity)", "Product quality constraints (spec database)", "Downstream logistics (tank levels, pipeline schedules)"],
        "metrics": {"throughput_increase_pct": 7.8, "margin_per_barrel_usd": 4.82, "bottleneck_utilization_pct": 94.3, "production_planning_time_hours": 1.2, "annual_revenue_impact_usd": 8200000},
        "decisions": [
            {"id": "D-THR-001", "description": "Optimize crude throughput allocation across units", "type": "digital", "frequency": "per-shift", "confidence": 0.88},
            {"id": "D-THR-002", "description": "Identify and flag throughput bottleneck", "type": "digital", "frequency": "real-time", "confidence": 0.91},
            {"id": "D-THR-003", "description": "Recommend product slate change for margin optimization", "type": "digital", "frequency": "daily", "confidence": 0.85},
            {"id": "D-THR-004", "description": "Authorize temporary rate increase above normal operating limit", "type": "physical", "frequency": "weekly", "confidence": 0.87},
        ],
    },
]


SAMPLE_ALERTS = [
    {"severity": "CRITICAL", "message": "CDU-001 temperature spike: 412°C (limit: 385°C) — Feed rate reduction required", "source": "Safety Agent", "workflow_id": 1, "sensor_id": "CDU-001"},
    {"severity": "CRITICAL", "message": "H2S concentration at HDS off-gas header: 78 ppm (IDLH: 50 ppm) — Evacuate zone W-14", "source": "Safety Agent", "workflow_id": 1, "sensor_id": "HDS-001"},
    {"severity": "WARNING", "message": "FCC Main Air Blower MAB-001: Vibration 7.8 mm/s — bearing replacement needed within 14 days", "source": "Maintenance Agent", "workflow_id": 2, "sensor_id": "FCC-001"},
    {"severity": "WARNING", "message": "NOₓ emissions trending toward permit limit: 118/120 mg/Nm³ — reduce excess combustion air", "source": "Compliance Agent", "workflow_id": 4, "sensor_id": "STACK-001"},
    {"severity": "WARNING", "message": "CDU-001 reflux ratio sub-optimal: 2.8:1 vs recommended 2.45:1 — $620K/year energy waste", "source": "Energy Agent", "workflow_id": 3, "sensor_id": "CDU-001"},
    {"severity": "INFO", "message": "Predictive maintenance alert: VDU Vacuum Ejector EJ-201 lube oil change due in 12 days", "source": "Maintenance Agent", "workflow_id": 2, "sensor_id": "VDU-001"},
    {"severity": "INFO", "message": "Carbon emission optimization: AI reduced Scope 1 CO₂ by 528 tonnes this month vs. baseline", "source": "Compliance Agent", "workflow_id": 9, "sensor_id": "CEMS-001"},
    {"severity": "WARNING", "message": "CRF-001 Net Gas Compressor K-501: Vibration trending upward — escalate monitoring", "source": "Maintenance Agent", "workflow_id": 2, "sensor_id": "CRF-001"},
    {"severity": "INFO", "message": "Supply chain forecast updated: Diesel demand +8% next 30 days — adjust product slate", "source": "Supervisor Agent", "workflow_id": 6, "sensor_id": None},
    {"severity": "CRITICAL", "message": "ESD prediction: FCC riser temperature deviation pattern detected — 87% probability of ESD in 28 minutes", "source": "Safety Agent", "workflow_id": 7, "sensor_id": "FCC-001"},
]


def seed_database(db: Session) -> None:
    """Populate database with initial data if empty."""
    if db.query(Workflow).count() > 0:
        return  # Already seeded

    rng = random.Random(123)
    now = datetime.utcnow()

    # Seed workflows
    workflow_objects = []
    for i, wf_data in enumerate(WORKFLOWS):
        last_run = now - timedelta(hours=rng.randint(0, 48))
        wf = Workflow(
            **wf_data,
            last_run=last_run,
        )
        db.add(wf)
        workflow_objects.append(wf)

    db.flush()  # get IDs

    # Seed alerts
    for i, alert_data in enumerate(SAMPLE_ALERTS):
        ts = now - timedelta(hours=rng.randint(0, 8), minutes=rng.randint(0, 59))
        resolved = rng.random() < 0.3
        alert = Alert(
            severity=alert_data["severity"],
            message=alert_data["message"],
            source=alert_data.get("source"),
            workflow_id=alert_data.get("workflow_id"),
            sensor_id=alert_data.get("sensor_id"),
            resolved=resolved,
            resolved_at=ts + timedelta(minutes=rng.randint(10, 60)) if resolved else None,
            timestamp=ts,
        )
        db.add(alert)

    # Seed some sensor readings
    sensors = [
        ("CDU-001-T", "temperature", 360, "°C", "CDU-001"),
        ("CDU-001-P", "pressure", 1.5, "bar", "CDU-001"),
        ("HDS-001-H2S", "h2s", 2.0, "ppm", "HDS-001"),
        ("FCC-001-T", "temperature", 520, "°C", "FCC-001"),
    ]
    for j in range(20):
        ts = now - timedelta(hours=j * 1.2)
        for sensor_id, sensor_type, base_val, unit, location in sensors:
            val = base_val + rng.gauss(0, base_val * 0.02)
            is_anomaly = rng.random() < 0.05
            if is_anomaly:
                val *= rng.uniform(1.1, 1.3)
            db.add(SensorReading(
                sensor_id=sensor_id,
                sensor_type=sensor_type,
                value=round(val, 2),
                unit=unit,
                location=location,
                is_anomaly=is_anomaly,
                timestamp=ts,
            ))

    db.commit()
    print("✅ Database seeded with workflows, alerts, and sensor readings")
