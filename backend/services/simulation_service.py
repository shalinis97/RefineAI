"""
Simulation Service — generates realistic refinery sensor data with occasional anomalies.
Used in demo mode and for seeding the database with realistic time-series data.
"""
import random
import math
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from models.schemas import SensorDataPoint


class SimulationService:
    """
    Generates synthetic but realistic oil & gas refinery sensor data.
    Models include:
      - Distillation column temperatures (CDU, VDU, FCC)
      - Pressure across units
      - H2S concentration in gas streams
      - Equipment health degradation curves
      - Energy consumption correlated with throughput
    """

    EQUIPMENT_UNITS = [
        {"id": "CDU-001", "name": "Crude Distillation Unit 1", "base_temp": 360, "base_pressure": 1.5},
        {"id": "CDU-002", "name": "Crude Distillation Unit 2", "base_temp": 355, "base_pressure": 1.4},
        {"id": "VDU-001", "name": "Vacuum Distillation Unit", "base_temp": 410, "base_pressure": 0.05},
        {"id": "FCC-001", "name": "Fluid Catalytic Cracker", "base_temp": 520, "base_pressure": 2.8},
        {"id": "HDS-001", "name": "Hydrodesulfurization Unit", "base_temp": 340, "base_pressure": 45},
        {"id": "CRF-001", "name": "Catalytic Reformer", "base_temp": 490, "base_pressure": 25},
        {"id": "ALK-001", "name": "Alkylation Unit", "base_temp": 15, "base_pressure": 8},
        {"id": "ISM-001", "name": "Isomerization Unit", "base_temp": 150, "base_pressure": 28},
    ]

    ANOMALY_PROBABILITY = 0.05  # 5% chance per data point

    def __init__(self):
        self._rng = random.Random(42)  # seeded for reproducibility in tests
        self._health_scores: Dict[str, float] = {
            eq["id"]: self._rng.uniform(75, 98) for eq in self.EQUIPMENT_UNITS
        }
        self._anomaly_state: Dict[str, bool] = {
            eq["id"]: False for eq in self.EQUIPMENT_UNITS
        }

    # ─── Public API ───────────────────────────────────────────────────────────

    def get_live_readings(self) -> Dict[str, Any]:
        """Single snapshot of all sensors right now."""
        now = datetime.utcnow()
        readings = {}
        for eq in self.EQUIPMENT_UNITS:
            readings[eq["id"]] = self._generate_reading(eq, now)
        return readings

    def get_time_series(self, hours: int = 24, points: int = 48) -> List[SensorDataPoint]:
        """
        Generate time-series data for the last `hours` hours with `points` data points.
        Used for the sensor chart on the dashboard.
        """
        now = datetime.utcnow()
        interval = timedelta(hours=hours) / points
        data_points: List[SensorDataPoint] = []

        # Use CDU-001 as the primary chart source
        cdu = next(e for e in self.EQUIPMENT_UNITS if e["id"] == "CDU-001")
        fcc = next(e for e in self.EQUIPMENT_UNITS if e["id"] == "FCC-001")
        hds = next(e for e in self.EQUIPMENT_UNITS if e["id"] == "HDS-001")

        for i in range(points):
            t = now - timedelta(hours=hours) + interval * i
            phase = (i / points) * 2 * math.pi  # sinusoidal drift
            anomaly = self._rng.random() < self.ANOMALY_PROBABILITY

            temp = cdu["base_temp"] + 15 * math.sin(phase) + self._rng.gauss(0, 3)
            pressure = cdu["base_pressure"] + 0.3 * math.cos(phase) + self._rng.gauss(0, 0.05)
            flow = 450 + 30 * math.sin(phase + 0.5) + self._rng.gauss(0, 5)
            h2s = max(0, 2.5 + 1.5 * math.sin(phase * 2) + self._rng.gauss(0, 0.3))
            energy = 85 + 12 * math.sin(phase) + self._rng.gauss(0, 2)
            health = max(60, min(100, 88 - 0.1 * i + self._rng.gauss(0, 1.5)))

            if anomaly:
                spike_type = self._rng.choice(["temp", "pressure", "h2s"])
                if spike_type == "temp":
                    temp += self._rng.uniform(25, 55)
                elif spike_type == "pressure":
                    pressure += self._rng.uniform(8, 20)
                else:
                    h2s += self._rng.uniform(15, 45)

            data_points.append(SensorDataPoint(
                timestamp=t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                temperature=round(temp, 2),
                pressure=round(max(0.1, pressure), 3),
                flow_rate=round(max(0, flow), 1),
                h2s_ppm=round(max(0, h2s), 2),
                energy_mw=round(max(0, energy), 2),
                equipment_health=round(health, 1),
            ))

        return data_points

    def get_equipment_health(self) -> List[Dict[str, Any]]:
        """Current health scores for all equipment units."""
        health_items = []
        for eq in self.EQUIPMENT_UNITS:
            # Slowly degrade health
            self._health_scores[eq["id"]] = max(
                45, self._health_scores[eq["id"]] - self._rng.uniform(0, 0.3)
            )
            score = self._health_scores[eq["id"]]
            status = "critical" if score < 60 else "warning" if score < 75 else "good"
            health_items.append({
                "equipment_id": eq["id"],
                "name": eq["name"],
                "health_score": round(score, 1),
                "status": status,
                "last_maintenance": self._days_since_maintenance(eq["id"]),
            })
        return health_items

    def get_energy_trend(self, days: int = 30) -> List[Dict[str, Any]]:
        """30-day energy consumption trend."""
        now = datetime.utcnow()
        trend = []
        baseline_mw = 95.0

        for d in range(days):
            date = now - timedelta(days=days - d)
            # Gradual improvement due to AI optimization
            optimization_effect = 0.3 * d  # % improvement over time
            consumption = baseline_mw - optimization_effect + self._rng.gauss(0, 2)
            savings_pct = max(0, (baseline_mw - consumption) / baseline_mw * 100)
            trend.append({
                "date": date.strftime("%Y-%m-%d"),
                "consumption_mw": round(consumption, 2),
                "baseline_mw": baseline_mw,
                "savings_pct": round(savings_pct, 2),
            })
        return trend

    def get_alert_frequency(self) -> List[Dict[str, Any]]:
        """Alert distribution by type for analytics."""
        return [
            {"alert_type": "Temperature Anomaly", "count": self._rng.randint(12, 28), "color": "#ef4444"},
            {"alert_type": "Pressure Deviation", "count": self._rng.randint(8, 18), "color": "#f59e0b"},
            {"alert_type": "H2S Spike", "count": self._rng.randint(3, 10), "color": "#8b5cf6"},
            {"alert_type": "Equipment Degradation", "count": self._rng.randint(5, 15), "color": "#3b82f6"},
            {"alert_type": "Compliance Breach", "count": self._rng.randint(1, 5), "color": "#10b981"},
            {"alert_type": "Energy Inefficiency", "count": self._rng.randint(6, 14), "color": "#06b6d4"},
        ]

    def get_dashboard_kpis(self) -> Dict[str, Any]:
        """Compute live KPI values for the dashboard."""
        return {
            "active_alerts_today": self._rng.randint(4, 18),
            "critical_alerts": self._rng.randint(0, 3),
            "energy_efficiency_pct": round(self._rng.uniform(87.5, 94.2), 1),
            "equipment_health_avg": round(self._rng.uniform(78.0, 91.0), 1),
            "compliance_score": round(self._rng.uniform(94.0, 99.5), 1),
            "throughput_barrels_day": round(self._rng.uniform(95000, 115000), 0),
            "co2_reduction_tons_month": round(self._rng.uniform(420, 680), 1),
            "predictive_maintenance_savings_usd": round(self._rng.uniform(38000, 62000), 0),
            "trends": {
                "active_alerts_today": "down",
                "energy_efficiency_pct": "up",
                "equipment_health_avg": "stable",
                "compliance_score": "up",
                "throughput_barrels_day": "up",
                "co2_reduction_tons_month": "up",
            },
        }

    def generate_realistic_alert(self) -> Dict[str, Any]:
        """Generate a single realistic alert for seeding."""
        templates = [
            ("CRITICAL", "CDU-001", "Temperature spike to {val}°C detected in Crude Distillation Unit 1 — exceeds safety threshold of 385°C", 388, 430),
            ("CRITICAL", "HDS-001", "H2S concentration reached {val} ppm in HDS off-gas stream — HAZMAT protocol triggered", 45, 120),
            ("WARNING",  "FCC-001", "Catalyst activity declining — regeneration efficiency at {val}% (threshold: 75%)", 68, 74),
            ("WARNING",  "VDU-001", "Vacuum distillation column pressure variance: {val} mbar (normal: ±50 mbar)", 120, 200),
            ("WARNING",  "CRF-001", "Catalytic reformer outlet temperature drifting: {val}°C (setpoint: 490°C)", 512, 530),
            ("INFO",     "CDU-002", "Routine de-salter flush completed — crude quality index improved to {val}", 94, 98),
            ("INFO",     "ALK-001", "Alkylation unit feed composition shift — AI recommending catalyst top-up in {val} hours", 18, 36),
            ("WARNING",  "ISM-001", "Isomerization yield below target: {val}% (target: 78%)", 71, 77),
            ("CRITICAL", "CDU-001", "Emergency pressure relief valve activated on column T-101 — pressure: {val} bar", 52, 65),
            ("INFO",     "ENERGY", "AI energy optimization saved {val} MW-h in the last 4-hour window", 12, 28),
        ]
        template = self._rng.choice(templates)
        severity, sensor_id, msg_template, low, high = template
        val = self._rng.randint(low, high) if isinstance(low, int) else round(self._rng.uniform(low, high), 1)
        return {
            "severity": severity,
            "message": msg_template.format(val=val),
            "sensor_id": sensor_id,
            "source": "SimulationService",
        }

    # ─── Internals ────────────────────────────────────────────────────────────

    def _generate_reading(self, equipment: Dict, timestamp: datetime) -> Dict[str, Any]:
        phase = timestamp.hour / 24 * 2 * math.pi
        anomaly = self._rng.random() < self.ANOMALY_PROBABILITY
        temp = equipment["base_temp"] + 8 * math.sin(phase) + self._rng.gauss(0, 2)
        pressure = equipment["base_pressure"] + 0.1 * math.cos(phase) + self._rng.gauss(0, 0.02)
        if anomaly:
            temp += self._rng.uniform(20, 50)
        return {
            "sensor_id": equipment["id"],
            "temperature": round(temp, 2),
            "pressure": round(max(0.01, pressure), 3),
            "is_anomaly": anomaly,
            "timestamp": timestamp.isoformat(),
        }

    def _days_since_maintenance(self, equipment_id: str) -> str:
        days = self._rng.randint(3, 120)
        if days == 1:
            return "Yesterday"
        if days < 7:
            return f"{days} days ago"
        if days < 30:
            weeks = days // 7
            return f"{weeks} week{'s' if weeks > 1 else ''} ago"
        months = days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
