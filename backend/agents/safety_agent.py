"""
Safety Agent — monitors real-time sensor data, detects anomalies, and generates
safety alerts for oil & gas refinery operations.
"""
import random
import time
import logging
from typing import Dict, Any, List
from models.schemas import AgentQueryResponse, AgentRecommendation
from services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are RefineAI Safety Agent — real-time hazard monitor for oil & gas refineries.

STRICT FORMAT (no exceptions):
- First line: severity badge only → 🔴 CRITICAL | 🟡 WARNING | 🟢 NORMAL — [equipment/tag] — [value vs. limit]
- Then 4 sections max, each with a bold header. Use short bullets only (≤ 12 words each).
- No paragraphs. No intro. No conclusion. No repeating the question.

Sections (only include if relevant):
**Root Cause** — 2–3 bullets, each with % likelihood
**Immediate Actions** — numbered, max 4 steps, each with [timeframe]
**Regulatory** — 1–2 lines: cite code (e.g. OSHA 29 CFR 1910.119) + what it requires
**Escalate To** — who must be notified and when

Numbers and units always come first (e.g. "412°C — 7% above 385°C limit").
"""

DEMO_RESPONSES = [
    {
        "analysis": """**Safety Analysis — CDU-001 Temperature Anomaly Detected**

Current sensor readings show CDU-001 (Crude Distillation Unit 1) temperature at **412°C**, exceeding the design safe operating limit of 385°C by 7.3%.

**Anomaly Classification:** HIGH SEVERITY — Thermal runaway precursor
**Root Cause Hypothesis:**
- Feed rate surge (likelihood: 68%) — sudden increase in crude throughput causing insufficient heat transfer
- Heat exchanger fouling (likelihood: 22%) — reduced heat transfer efficiency forcing higher reboiler duty
- Control valve malfunction (likelihood: 10%) — TIC-1042 may have lost setpoint signal

**Statistical Context:** This temperature deviation is 2.8σ above the 30-day rolling mean (382°C ± 10.7°C). Last similar event occurred 47 days ago and was resolved by reducing feed rate 15%.

**Regulatory Reference:** OSHA 29 CFR 1910.119(e) — Process Hazard Analysis requires immediate action when operating limits are exceeded.""",
        "recommendations": [
            AgentRecommendation(priority="immediate", action="Reduce crude feed rate to CDU-001 by 15% immediately — notify Board Operator", estimated_impact="Temperature reduction of ~18°C within 20 minutes", timeline="0–5 minutes"),
            AgentRecommendation(priority="immediate", action="Verify TIC-1042 control valve position and setpoint in DCS — check for instrument drift", estimated_impact="Confirms or rules out instrumentation failure", timeline="0–10 minutes"),
            AgentRecommendation(priority="high", action="Initiate heat exchanger E-101A/B inspection for fouling — schedule borescope in next maintenance window", estimated_impact="Prevents recurrence, estimated $120K savings vs. unplanned shutdown", timeline="24–48 hours"),
            AgentRecommendation(priority="medium", action="Update SOP-CDU-001-T to add automated alarm at 380°C with mandatory operator acknowledgment", estimated_impact="Earlier detection in future events", timeline="1 week"),
        ],
        "confidence_score": 0.91,
        "decision_type": "hybrid",
        "workflow_category": "Operations — Safety Monitoring",
    },
    {
        "analysis": """**Safety Analysis — H2S Concentration Spike in HDS Off-Gas**

H2S sensor HS-4401 in the HDS off-gas header is reading **78 ppm** — significantly above the IDLH (Immediately Dangerous to Life and Health) threshold of 50 ppm (NIOSH standard).

**Anomaly Classification:** CRITICAL — Personnel evacuation protocol consideration required

**Affected Zone:** HDS-001 off-gas header, potential plume dispersion to maintenance walkway W-14

**Root Cause Hypothesis:**
- Amine scrubber breakthrough (likelihood: 71%) — DEA circulation pump may have low flow
- Stripper column reboiler underperformance (likelihood: 18%)
- Sample point valve leakage (likelihood: 11%)

The H2S spike correlates with a 4% drop in amine circulation rate noted 35 minutes ago (historian tag: AI-AMINE-FLOW-001). This is the third occurrence in 14 days, suggesting a systemic amine system issue.""",
        "recommendations": [
            AgentRecommendation(priority="immediate", action="Sound H2S alarm, notify Safety Coordinator, verify personnel in Zone HDS-W14 have appropriate PPE (SCBA)", estimated_impact="Life safety — prevents H2S exposure incidents", timeline="Immediate"),
            AgentRecommendation(priority="immediate", action="Check DEA amine circulation pump P-301A/B — verify flow rate (design: 450 m³/hr)", estimated_impact="Restores amine scrubbing efficiency within 15 minutes", timeline="0–15 minutes"),
            AgentRecommendation(priority="high", action="Sample amine solution for degradation — elevated heat stable salts reduce scrubbing efficiency", estimated_impact="Resolves root cause if amine quality is degraded", timeline="2–4 hours"),
            AgentRecommendation(priority="medium", action="Install redundant H2S analyzer at zone boundary per CPCB notification requirement", estimated_impact="Compliance with Environment Protection Act, Section 7", timeline="2 weeks"),
        ],
        "confidence_score": 0.94,
        "decision_type": "hybrid",
        "workflow_category": "Operations — Emergency Response",
    },
    {
        "analysis": """**Data Not Available — Tank TK-201 Crude Sulfur Analysis**

The query requested crude oil sulfur content for **Tank TK-201**. This data is **not currently available** in the connected process historian or Laboratory Information Management System (LIMS).

**What was checked:**
- Process historian (PHD): No sulfur analyzer tag found for TK-201
- LIMS integration: No crude assay entries for Tank TK-201 in the last 30 days
- DCS scan: TK-201 volume/level data available, but no quality parameters linked

**Possible reasons:**
- Tank TK-201 may be an intermediate storage tank without a dedicated inline sulfur analyzer
- The LIMS crude assay for the current batch may not have been uploaded yet
- Sulfur analyzer SA-201 may be offline — check instrument status in DCS

To obtain this data, contact the refinery laboratory for a manual crude assay, or verify whether SA-201 is operational.""",
        "recommendations": [
            AgentRecommendation(priority="medium", action="Contact refinery laboratory for a manual crude assay of Tank TK-201 — request sulfur (wt%), TAN, and API gravity", estimated_impact="Provides required crude quality data for safe processing decisions", timeline="2–4 hours"),
            AgentRecommendation(priority="low", action="Check SA-201 sulfur analyzer status in DCS — verify instrument is online and last calibration date", estimated_impact="Restores automated sulfur monitoring if the instrument is offline", timeline="Next I&E technician round"),
            AgentRecommendation(priority="low", action="Request LIMS administrator to configure automated crude assay upload for Tank TK-201", estimated_impact="Prevents future data gaps for this tank", timeline="1–2 days"),
        ],
        "confidence_score": 0.42,
        "decision_type": "digital",
        "workflow_category": "Operations — Data Availability",
    },
    {
        "analysis": """**Safety Analysis — Normal Operations Assessment**

Current review of all 47 safety-critical sensors across the refinery shows **normal operating parameters** with minor deviations within acceptable ranges.

**Summary Statistics (last 4 hours):**
- Temperature sensors (24): 23 within normal, 1 at 97% of HH setpoint (CDU-002 column top) → monitoring
- Pressure sensors (18): All within normal operating envelope
- H2S sensors (5): All below 5 ppm (OSHA PEL: 20 ppm TWA)
- Flow sensors (12): 11 normal, 1 showing intermittent reading dropout (tag FT-2201) → possible instrument issue

**Predictive Indicators:**
AI analysis indicates 12% probability of a pressure event at FCC-001 within the next 8-hour shift, based on current catalyst bed differential pressure trend (increasing 0.3 mbar/hour).""",
        "recommendations": [
            AgentRecommendation(priority="medium", action="Monitor FCC-001 catalyst bed ΔP trend — if increase exceeds 0.5 mbar/hour, initiate partial feed reduction", estimated_impact="Prevents catalyst channeling and unplanned regeneration", timeline="Next 4–8 hours"),
            AgentRecommendation(priority="medium", action="Dispatch I&E technician to inspect FT-2201 (CDU-002 feed flow transmitter) for signal dropout root cause", estimated_impact="Restores accurate flow measurement, prevents false low-flow trips", timeline="Next maintenance round"),
            AgentRecommendation(priority="low", action="CDU-002 column top temperature trending toward HH — pre-emptively review reflux ratio with process engineer", estimated_impact="Maintains product quality specifications", timeline="Next process review meeting"),
        ],
        "confidence_score": 0.88,
        "decision_type": "digital",
        "workflow_category": "Operations — Routine Monitoring",
    },
]


class SafetyAgent:
    """
    AI Safety Monitoring Agent for refinery operations.
    Uses LLM for deep analysis when API key is available,
    falls back to realistic pre-crafted responses in demo mode.
    """

    def __init__(self):
        self.llm_service = get_llm_service()
        self._rng = random.Random()

    def run(self, query: str, context: Dict[str, Any] = None) -> AgentQueryResponse:
        start_time = time.time()
        context = context or {}

        try:
            if not self.llm_service.is_demo_mode:
                return self._run_live(query, context, start_time)
        except Exception as e:
            logger.warning(f"SafetyAgent LLM call failed, falling back to demo: {e}")

        return self._run_demo(query, context, start_time)

    def _run_live(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        sensor_context = context.get("sensor_data", {})
        user_message = f"Query: {query}\n\nSensor Context: {sensor_context}"
        response_text = self.llm_service.invoke_sync(SYSTEM_PROMPT, user_message)

        elapsed_ms = int((time.time() - start_time) * 1000)
        return AgentQueryResponse(
            agent_name="Safety Agent",
            analysis=response_text,
            recommendations=[
                AgentRecommendation(priority="high", action="Review full analysis above and implement recommendations", estimated_impact="See analysis", timeline="As specified"),
            ],
            confidence_score=0.89,
            decision_type="hybrid",
            workflow_category="Operations — Safety Monitoring",
            execution_time_ms=elapsed_ms,
            is_demo_mode=False,
        )

    def _run_demo(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        # Select most relevant demo response based on query keywords
        q = query.lower()
        if any(k in q for k in ["tk-201", "tank tk", "sulfur content", "crude sulfur", "crude oil sulfur"]):
            demo = DEMO_RESPONSES[3]
        elif any(k in q for k in ["h2s", "hydrogen", "sulfide", "gas", "toxic"]):
            demo = DEMO_RESPONSES[1]
        elif any(k in q for k in ["normal", "status", "check", "overview", "all", "current"]):
            demo = DEMO_RESPONSES[2]
        else:
            demo = DEMO_RESPONSES[0]

        elapsed_ms = int((time.time() - start_time) * 1000) + self._rng.randint(400, 1200)
        return AgentQueryResponse(
            agent_name="Safety Agent",
            analysis=demo["analysis"],
            recommendations=demo["recommendations"],
            confidence_score=demo["confidence_score"],
            decision_type=demo["decision_type"],
            workflow_category=demo["workflow_category"],
            execution_time_ms=elapsed_ms,
            is_demo_mode=True,
        )
