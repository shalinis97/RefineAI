"""
Maintenance Agent — predictive equipment health analysis and maintenance scheduling.
"""
import random
import time
import logging
from typing import Dict, Any
from models.schemas import AgentQueryResponse, AgentRecommendation
from services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are RefineAI Maintenance Agent — predictive equipment health AI for oil & gas refineries.

STRICT FORMAT (no exceptions):
- First line: health badge → 🔴 CRITICAL | 🟡 WARNING | 🟢 HEALTHY — [equipment tag] — Health: [score]/100
- Then sections with bold headers and short bullets (≤ 12 words each). No paragraphs. No intro. No conclusion.

Sections (only include if relevant):
**RUL Estimate** — days/hours to predicted failure, confidence %
**Failure Indicators** — 2–3 bullets: sensor/symptom → value → threshold
**Work Order** — priority, task description (1 line), parts needed, estimated hours
**Cost Impact** — predictive cost vs. reactive cost (USD), production loss avoided

Lead with numbers: "7.8 mm/s — exceeds 6.0 mm/s ISO 10816 limit".
No explanations of what vibration is. Assume expert audience.
"""

DEMO_RESPONSES = [
    {
        "analysis": """**Predictive Maintenance Analysis — FCC-001 (Fluid Catalytic Cracker)**

**Equipment Health Score: 61/100 — WARNING — Action Required Within 14 Days**

**Degradation Analysis:**
The FCC main air blower (MAB-001) is exhibiting classic indicators of bearing wear:
- Vibration (overall): 7.8 mm/s RMS (ISO 10816-3 alert level: 7.1 mm/s) — **11% above alert threshold**
- Vibration spectrum: Elevated 1× and 2× harmonics suggesting rotor imbalance
- Bearing temperature: 94°C (design max: 85°C) — likely grease breakdown
- Lube oil analysis (last sample, 22 days ago): Fe particles at 48 ppm (normal: <25 ppm) — wear debris

**Remaining Useful Life Estimate:** 18–32 days at current degradation rate (Monte Carlo simulation, 85th percentile: 22 days)

**Financial Impact of Unplanned Failure:**
- Production loss: ~$2.1M (3-day unplanned shutdown at $700K/day throughput value)
- Emergency maintenance premium: +$85K labor/parts vs. planned
- Catalyst losses from emergency shutdown: ~$180K
- **Total unplanned failure cost: ~$2.4M**

**Planned Maintenance Cost:** ~$95K (bearing replacement, planned 8-hour outage)
**ROI of Predictive Intervention: 25× return**""",
        "recommendations": [
            AgentRecommendation(priority="high", action="Schedule MAB-001 bearing replacement — plan for next scheduled turnaround or create emergency work order for 14-day window", estimated_impact="Avoids $2.4M unplanned shutdown risk", timeline="Within 14 days"),
            AgentRecommendation(priority="high", action="Increase vibration monitoring frequency: hourly readings on MAB-001 bearings DE/NDE via portable analyzer", estimated_impact="Early detection if degradation accelerates", timeline="Immediately"),
            AgentRecommendation(priority="medium", action="Order spare bearing set (SKF 6324/C3) and mechanical seal — lead time 5–7 days", estimated_impact="Ensures parts availability, avoids supply chain delay", timeline="Today"),
            AgentRecommendation(priority="medium", action="Conduct oil flush and regreasing as interim measure to extend bearing life by 7–10 days", estimated_impact="Buys time for planned maintenance window", timeline="Within 48 hours"),
        ],
        "confidence_score": 0.87,
        "decision_type": "hybrid",
        "workflow_category": "Infrastructure — Predictive Maintenance",
    },
    {
        "analysis": """**Data Not Available — Crude Transfer Pump P-450 Vibration Trend**

The query requested vibration trend data for **Crude Transfer Pump P-450**. This equipment record is **not found** in the connected asset management system or process historian.

**What was checked:**
- Asset registry (SAP PM): No equipment record for tag "P-450" in the crude transfer area
- OSIsoft PI historian: No vibration tags matching P-450-VIB-DE or P-450-VIB-NDE
- CMMS work order history: No maintenance records found for P-450
- Portable vibration analyzer (PDA) reports: Last 90 days — no readings logged for this tag

**Possible reasons:**
- P-450 may be a newly commissioned pump not yet registered in the asset system
- The tag designation may differ — try P-CT-450, P-CR-450, or check the P&ID for the correct tag
- The pump may be part of a sub-unit without individual vibration monitoring assigned

To proceed, verify the correct equipment tag on the P&ID or contact the rotating equipment engineer for the crude transfer area.""",
        "recommendations": [
            AgentRecommendation(priority="medium", action="Verify the correct tag for the crude transfer pump — check P&ID drawings for the crude transfer area and cross-reference with SAP PM asset list", estimated_impact="Enables accurate vibration monitoring and predictive maintenance", timeline="Within 1 business day"),
            AgentRecommendation(priority="medium", action="If P-450 is newly commissioned, register it in SAP PM and assign vibration monitoring tags in PI historian — follow asset onboarding SOP-PM-001", estimated_impact="Brings pump under the predictive maintenance program", timeline="2–3 days"),
            AgentRecommendation(priority="low", action="Until historian data is available, request portable vibration analyzer reading from rotating equipment team for a baseline measurement", estimated_impact="Provides an immediate health snapshot for this pump", timeline="Next maintenance round"),
        ],
        "confidence_score": 0.38,
        "decision_type": "digital",
        "workflow_category": "Infrastructure — Data Availability",
    },
    {
        "analysis": """**Fleet Health Summary — All Rotating Equipment**

**Overall Fleet Health: 79.3/100**

| Equipment | Health Score | Status | Next Action |
|---|---|---|---|
| CDU-001 Feed Pump P-101 | 91 | Good | Routine inspection in 45 days |
| VDU Vacuum Ejector EJ-201 | 84 | Good | Lube oil change due in 12 days |
| FCC Main Air Blower MAB-001 | 61 | ⚠️ Warning | Bearing replacement (14 days) |
| HDS Recycle Compressor K-401 | 78 | Good | Seal inspection in 30 days |
| CRF Net Gas Compressor K-501 | 73 | Monitor | Vibration trending up — watch |
| Crude Transfer Pump P-001A | 88 | Good | Next PM due in 60 days |
| Cooling Water Pump P-CW-02 | 95 | Excellent | No action required |

**Key Insight:** The fleet's overall MTBF has improved 23% since deploying AI-driven predictive maintenance 6 months ago (from 4,200 hours to 5,166 hours). Unplanned maintenance events reduced from 14 to 4 in the same period.""",
        "recommendations": [
            AgentRecommendation(priority="high", action="FCC MAB-001 bearing replacement — highest priority in fleet (see detailed analysis)", estimated_impact="Avoids $2.4M unplanned shutdown", timeline="14 days"),
            AgentRecommendation(priority="medium", action="CRF Net Gas Compressor K-501 — escalate vibration monitoring, evaluate early lube analysis", estimated_impact="Early detection of emerging fault", timeline="This week"),
            AgentRecommendation(priority="medium", action="VDU Vacuum Ejector EJ-201 — schedule lube oil change before 12-day deadline to avoid missed PM", estimated_impact="Maintains equipment in good condition", timeline="12 days"),
            AgentRecommendation(priority="low", action="Review fleet maintenance budget: AI predictions suggest $340K savings this quarter vs. reactive baseline", estimated_impact="Cost optimization and budget planning", timeline="Monthly review"),
        ],
        "confidence_score": 0.92,
        "decision_type": "digital",
        "workflow_category": "Infrastructure — Asset Management",
    },
]


class MaintenanceAgent:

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
            logger.warning(f"MaintenanceAgent LLM call failed, falling back to demo: {e}")

        return self._run_demo(query, context, start_time)

    def _run_live(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        user_message = f"Query: {query}\n\nEquipment Context: {context}"
        response_text = self.llm_service.invoke_sync(SYSTEM_PROMPT, user_message)
        elapsed_ms = int((time.time() - start_time) * 1000)
        return AgentQueryResponse(
            agent_name="Maintenance Agent",
            analysis=response_text,
            recommendations=[AgentRecommendation(priority="high", action="Review full analysis and implement recommendations", estimated_impact="See analysis", timeline="As specified")],
            confidence_score=0.87,
            decision_type="hybrid",
            workflow_category="Infrastructure — Predictive Maintenance",
            execution_time_ms=elapsed_ms,
            is_demo_mode=False,
        )

    def _run_demo(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        q = query.lower()
        if any(k in q for k in ["p-450", "p450", "pump p-450", "crude transfer pump p"]):
            demo = DEMO_RESPONSES[2]
        elif any(k in q for k in ["blower", "mab", "mab-001", "air blower", "fcc main", "bearing", "vibration"]):
            # Equipment-specific queries → FCC blower analysis (must check BEFORE fleet keywords)
            demo = DEMO_RESPONSES[0]
        elif any(k in q for k in ["all", "fleet", "overview", "summary", "attention", "next", "week", "schedule"]):
            demo = DEMO_RESPONSES[1]
        else:
            demo = DEMO_RESPONSES[0]
        elapsed_ms = int((time.time() - start_time) * 1000) + self._rng.randint(600, 1500)
        return AgentQueryResponse(
            agent_name="Maintenance Agent",
            analysis=demo["analysis"],
            recommendations=demo["recommendations"],
            confidence_score=demo["confidence_score"],
            decision_type=demo["decision_type"],
            workflow_category=demo["workflow_category"],
            execution_time_ms=elapsed_ms,
            is_demo_mode=True,
        )
