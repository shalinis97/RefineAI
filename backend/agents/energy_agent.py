"""
Energy Agent — optimizes energy consumption across refinery units.
"""
import random
import time
import logging
from typing import Dict, Any
from models.schemas import AgentQueryResponse, AgentRecommendation
from services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are RefineAI Energy Agent — energy optimization AI for oil & gas refineries.

STRICT FORMAT (no exceptions):
- First line: efficiency badge → 🔴 INEFFICIENT | 🟡 SUBOPTIMAL | 🟢 OPTIMAL — [unit] — [current vs. target]
- Then sections with bold headers and short bullets (≤ 12 words each). No paragraphs. No intro. No conclusion.

Sections (only include if relevant):
**Inefficiencies Found** — bullet per issue: current value → target → gap
**Optimization Actions** — numbered, each with specific setpoint change and [timeframe]
**Savings Potential** — MW saved, USD/year, tCO₂/year (one line each)
**Standard Reference** — ISO 50001 / API 560 clause only, no explanations

Lead with numbers: "28% excess air → target 15% → 0.9 MW waste = $505K/year".
Be directive. Skip background context.
"""

DEMO_RESPONSES = [
    {
        "analysis": """**Energy Optimization Analysis — Distillation Complex**

**Current Performance: 89.2 MW total consumption — 8.4% above optimal baseline**

**Top 5 Optimization Opportunities Identified:**

**1. CDU Preheat Train Heat Integration (Highest Impact)**
- Current crude preheat duty: 142 GJ/hr using fired heater H-101
- Heat integration analysis shows 18 GJ/hr recoverable from vacuum residue stream (340°C → 195°C)
- Opportunity: Install heat exchanger E-NEW-01 (shell & tube, 280 m² area, TEMA R class)
- **Savings: 3.2 MW fired heater duty = $1.8M/year at $18/GJ natural gas price**

**2. Atmospheric Column Reflux Optimization**
- Current reflux ratio (CDU-001): 2.8:1 (set 18 months ago, never re-optimized)
- AI model of column hydraulics suggests 2.4:1 is feasible at current crude slate without product spec impact
- **Savings: 1.1 MW reboiler duty = $620K/year**

**3. Compressor Suction Throttle → VFD Conversion**
- K-201 (Naphtha stabilizer overhead compressor) uses suction throttle control (85% efficient)
- VFD installation would increase to 96% efficiency at variable throughput
- **Savings: 0.8 MW = $450K/year, payback 2.1 years**

**4. Steam Trap Survey — Estimated 23% Failure Rate**
- Statistical model on 340-trap inventory suggests ~78 failed traps (industry average: 15–25%)
- Failed traps waste ~2.4 tonnes/hr LP steam (4.8 bar)
- **Savings: 2.1 MW equivalent = $1.1M/year**

**5. Fired Heater H-101 Excess Air Reduction**
- Current excess air: 28% (stack O₂: 5.2%)
- Optimal excess air for natural gas: 15% (stack O₂: 3.0%)
- **Savings: 0.9 MW = $505K/year, also reduces NOₓ by 18%**

**Total Identified Savings: 8.1 MW = $4.48M/year | 9,100 tCO₂/year avoided**""",
        "recommendations": [
            AgentRecommendation(priority="immediate", action="Reduce CDU-001 reflux ratio from 2.8:1 to 2.45:1 — implement in DCS in next operator round. Monitor product specs hourly for 48 hrs", estimated_impact="$620K/year, implementable today at zero cost", timeline="Today"),
            AgentRecommendation(priority="immediate", action="Adjust H-101 combustion air damper to reduce excess air from 28% to 17% — verify CO in stack remains <100 ppm", estimated_impact="$505K/year savings, 18% NOₓ reduction", timeline="0–4 hours"),
            AgentRecommendation(priority="high", action="Commission steam trap survey on LP and MP steam headers — prioritize J-deck and pipe rack B-03", estimated_impact="Up to $1.1M/year after repair program", timeline="2–4 weeks"),
            AgentRecommendation(priority="high", action="Initiate FEED study for crude preheat heat exchanger E-NEW-01 — highest single ROI project", estimated_impact="$1.8M/year, 14-month payback", timeline="3–6 months for FEED"),
        ],
        "confidence_score": 0.89,
        "decision_type": "hybrid",
        "workflow_category": "Operations — Energy Efficiency",
    },
    {
        "analysis": """**Data Not Available — CRF-001 Reformer Steam Balance**

The query requested steam balance data for **Reformer Unit CRF-001**. This specific data is **not currently available** in the connected energy management system or process historian.

**What was checked:**
- PI historian: Steam flow tags for CRF-001 inlet/outlet searched — only aggregate site steam headers (LP/MP/HP) found; unit-level CRF steam meters not individually tagged
- Energy Management System (EMS): CRF-001 energy sub-meter last reported 8 days ago — connection may be offline
- ISO 50001 energy baseline model: CRF unit included in aggregate distillation complex baseline only, not disaggregated
- Last available CRF steam audit: 47 days ago (monthly audit cycle, next due in 13 days)

**Possible reasons:**
- CRF-001 unit-level steam meter (FM-CRF-501) may be offline or under calibration
- The EMS historian connection to the CRF sub-meter may have dropped after the recent DCS upgrade
- Unit-level steam metering may not have been part of the original scope — only site-wide meters in historian

To get current steam balance data, check if FM-CRF-501 is operational in DCS, or request a manual energy audit from the utilities team.""",
        "recommendations": [
            AgentRecommendation(priority="medium", action="Check FM-CRF-501 steam flow meter status in DCS — verify meter is online and EMS historian connection is active after recent DCS upgrade", estimated_impact="Restores real-time CRF steam monitoring for energy optimization", timeline="Within 4 hours"),
            AgentRecommendation(priority="medium", action="Request utilities team to perform a manual CRF-001 steam balance walkdown — measure inlet/outlet flows at isolation valves", estimated_impact="Provides immediate steam data for energy audit", timeline="Next maintenance shift"),
            AgentRecommendation(priority="low", action="Escalate CRF sub-metering to EMS project scope — add FM-CRF-501 tag to PI historian and ISO 50001 unit-level energy baseline", estimated_impact="Enables disaggregated energy monitoring per ISO 50001 Clause 6.3", timeline="2–4 weeks"),
        ],
        "confidence_score": 0.35,
        "decision_type": "digital",
        "workflow_category": "Operations — Data Availability",
    },
    {
        "analysis": """**Energy KPI Dashboard — Current Shift Performance**

**Overall Energy Index (OEI): 87.3 GJ/barrel** (vs. target 82.0, industry benchmark 85.0)
**Status: 6.5% above target — improvement opportunity of ~$2.8M/year**

**Unit-by-Unit Breakdown:**
- CDU-001: 28.1 GJ/bbl (target 26.5) — reflux ratio optimizable
- VDU-001: 18.4 GJ/bbl (target 17.8) — vacuum system efficiency sub-optimal
- FCC-001: 22.7 GJ/bbl (target 22.1) — regenerator air blower at high load
- HDS-001: 9.4 GJ/bbl (target 9.0) — hydrogen purity could be improved
- CRF-001: 11.2 GJ/bbl (target 10.8) — normal variation

**Carbon Footprint: 487 tCO₂/day** (Scope 1 direct emissions)
AI-driven optimizations have reduced this by 12.3% over 6 months (vs. 562 tCO₂/day baseline).

**Energy Cost Today:** $847K (natural gas + electricity at current spot prices)
**Forecasted with AI Optimizations:** $762K (-$85K/day, -$31M/year annualized)""",
        "recommendations": [
            AgentRecommendation(priority="high", action="VDU vacuum system: check steam ejector performance — low vacuum efficiency increasing reboiler duty", estimated_impact="0.6 GJ/bbl improvement = $900K/year", timeline="Next maintenance window"),
            AgentRecommendation(priority="medium", action="FCC regenerator — evaluate catalyst cooler bypass to reduce air blower load during low crude rate periods", estimated_impact="0.6 MW savings during partial load", timeline="Operations study — 1 week"),
            AgentRecommendation(priority="medium", action="HDS-001 hydrogen purity: purge rate optimization to reduce fresh H₂ consumption by 3%", estimated_impact="$280K/year at current H₂ production cost", timeline="Process engineer review — 2 days"),
            AgentRecommendation(priority="low", action="Submit updated Scope 1 emissions data to CDP (Carbon Disclosure Project) — AI tracking confirms 12.3% reduction vs. baseline", estimated_impact="ESG reporting compliance, investor confidence", timeline="Monthly reporting cycle"),
        ],
        "confidence_score": 0.86,
        "decision_type": "digital",
        "workflow_category": "Operations — Energy Monitoring",
    },
]


class EnergyAgent:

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
            logger.warning(f"EnergyAgent LLM call failed, falling back to demo: {e}")

        return self._run_demo(query, context, start_time)

    def _run_live(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        user_message = f"Query: {query}\n\nEnergy Context: {context}"
        response_text = self.llm_service.invoke_sync(SYSTEM_PROMPT, user_message)
        elapsed_ms = int((time.time() - start_time) * 1000)
        return AgentQueryResponse(
            agent_name="Energy Agent",
            analysis=response_text,
            recommendations=[AgentRecommendation(priority="high", action="Review full analysis and implement recommendations", estimated_impact="See analysis", timeline="As specified")],
            confidence_score=0.88,
            decision_type="digital",
            workflow_category="Operations — Energy Efficiency",
            execution_time_ms=elapsed_ms,
            is_demo_mode=False,
        )

    def _run_demo(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        q = query.lower()
        if any(k in q for k in ["crf", "reformer", "steam balance", "crf-001", "crf steam"]):
            demo = DEMO_RESPONSES[2]
        elif any(k in q for k in ["kpi", "dashboard", "current", "today", "status", "overview"]):
            demo = DEMO_RESPONSES[1]
        else:
            demo = DEMO_RESPONSES[0]
        elapsed_ms = int((time.time() - start_time) * 1000) + self._rng.randint(500, 1300)
        return AgentQueryResponse(
            agent_name="Energy Agent",
            analysis=demo["analysis"],
            recommendations=demo["recommendations"],
            confidence_score=demo["confidence_score"],
            decision_type=demo["decision_type"],
            workflow_category=demo["workflow_category"],
            execution_time_ms=elapsed_ms,
            is_demo_mode=True,
        )
