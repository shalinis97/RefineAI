"""
Compliance Agent — checks operations against OSHA, EPA, CPCB, and MOEF&CC regulations.
"""
import random
import time
import logging
from typing import Dict, Any
from models.schemas import AgentQueryResponse, AgentRecommendation
from services.llm_service import get_llm_service

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are RefineAI Compliance Agent — regulatory monitor for oil & gas refineries (OSHA/EPA/CPCB/ISO 14001).

STRICT FORMAT (no exceptions):
- First line: compliance badge → 🔴 VIOLATION | 🟡 AT RISK | 🟢 COMPLIANT — [parameter] — [value vs. limit]
- Then sections with bold headers and short bullets (≤ 12 words each). No paragraphs. No intro. No conclusion.

Sections (only include if relevant):
**Violations / Risks** — parameter, current value, limit, % over/under
**Mandatory Actions** — numbered, with regulatory deadline in [brackets]
**Penalty Exposure** — USD fine range or imprisonment term, one line per regulation
**Notifications Required** — who, which authority, by when

Lead with specifics: "NOₓ 118 mg/Nm³ — 1.7% below CPCB limit of 120 — breach projected in 2 weeks".
Cite exact code (29 CFR 1910.119(m)) not just the regulation name.
"""

DEMO_RESPONSES = [
    {
        "analysis": """**Compliance Status Report — Full Regulatory Audit**

**Overall Compliance Score: 96.2/100 — COMPLIANT**

**Regulatory Framework: CPCB/MOEF&CC + OSHA PSM**

---

**✅ IN COMPLIANCE (8/10 categories):**

1. **SO₂ Emissions:** 847 mg/Nm³ (limit: 1,200 mg/Nm³) — 29% margin
2. **Particulate Matter (PM₂.₅):** 42 mg/Nm³ (limit: 150 mg/Nm³) — 72% margin
3. **Effluent Treatment:** pH 7.2, TSS 28 mg/L (CPCB limit: 100 mg/L) — compliant
4. **Process Safety (PSM) — PHA completion:** 94% of required PHAs current — compliant
5. **Emergency Response Plan:** Updated 34 days ago — within 12-month requirement
6. **HAZMAT Inventory:** Below RMP reporting threshold for all substances except H₂S — managed
7. **Stack Monitoring:** All 12 continuous emission monitors (CEMS) operational — 99.2% uptime
8. **Spill Prevention (SPCC Plan):** Current, last amended 8 months ago

---

**⚠️ ATTENTION REQUIRED (2/10 categories):**

**9. NOₓ Emissions — MARGINAL**
- Current: 118 mg/Nm³ (limit: 120 mg/Nm³) — only 1.7% margin
- Trend: Increasing 0.8 mg/Nm³/week — at current rate, exceedance in 2–3 weeks
- Action: Reduce excess combustion air in fired heaters H-101, H-102, H-201

**10. Process Safety — MOC Documentation — OVERDUE**
- 3 Management of Change records outstanding (>30 days without closure)
- MOC-2024-089: CDU-001 feed pump impeller change — inspection overdue
- Regulatory risk: OSHA PSM audit finding, potential $15,625/day penalty""",
        "recommendations": [
            AgentRecommendation(priority="immediate", action="Reduce excess air in fired heaters H-101/H-102/H-201 to target NOₓ below 100 mg/Nm³ — 17% safety margin vs. 1.7% currently", estimated_impact="Avoids potential CPCB notice and $50K penalty risk", timeline="Today — within 4 hours"),
            AgentRecommendation(priority="high", action="Close 3 outstanding MOC records — schedule engineering review for MOC-2024-089 (CDU-001 feed pump)", estimated_impact="Eliminates OSHA PSM audit finding risk, potential $15,625/day citation", timeline="Within 5 business days"),
            AgentRecommendation(priority="medium", action="Submit Q3 environmental return to CPCB — next deadline: end of month. AI can auto-generate from CEMS historian data", estimated_impact="Regulatory compliance, avoids late submission penalty", timeline="By month end"),
            AgentRecommendation(priority="low", action="Schedule annual ISO 14001 surveillance audit — gap assessment recommended first given recent process changes", estimated_impact="Maintains certification, required for export contracts", timeline="Next quarter"),
        ],
        "confidence_score": 0.93,
        "decision_type": "digital",
        "workflow_category": "Business — Regulatory Compliance",
    },
    {
        "analysis": """**Data Not Available — Benzene Ambient Air Concentration at Fence Line Monitor FL-03**

The query requested benzene ambient air readings from **fence line monitor FL-03**. This data is **not available** in the connected CEMS or ambient air quality monitoring system.

**What was checked:**
- CPCB OCMMS portal: Only FL-01 and FL-02 fence line monitors are registered and transmitting data
- PI historian: No ambient benzene tag found for FL-03 (tags FL-01-BENZ and FL-02-BENZ exist and are active)
- Last site ambient air quality audit: Covered FL-01 and FL-02 only — FL-03 location not yet commissioned
- CPCB consent-to-operate conditions: Ambient benzene monitoring required at ≥2 fence line locations — currently met by FL-01 and FL-02

**Possible reasons:**
- FL-03 may be a planned future monitor not yet installed or commissioned
- FL-03 may have been decommissioned — check decommissioning records with the Environment team
- The CEMS data logger for FL-03 may have been disconnected during the recent network upgrade

**Regulatory note:** Current CPCB consent requires monitoring at minimum 2 fence line locations. FL-01 and FL-02 satisfy this requirement. FL-03 installation would provide additional coverage for the north perimeter.""",
        "recommendations": [
            AgentRecommendation(priority="medium", action="Confirm FL-03 fence line monitor status with the Environment & Safety team — check installation records and commissioning documents", estimated_impact="Clarifies whether this is a new monitor or a data connectivity issue", timeline="Within 1 business day"),
            AgentRecommendation(priority="medium", action="If FL-03 is installed but offline, reconnect CEMS data logger to PI historian and OCMMS portal — follow CEMS-SOP-004", estimated_impact="Restores data continuity; CPCB auditors may flag gaps in ambient air records", timeline="2–3 days"),
            AgentRecommendation(priority="low", action="Review current CPCB consent conditions to confirm whether a 3rd fence line monitor is mandated — update site environmental management plan accordingly", estimated_impact="Ensures full regulatory compliance and avoids potential consent violation", timeline="1 week"),
        ],
        "confidence_score": 0.40,
        "decision_type": "digital",
        "workflow_category": "Business — Data Availability",
    },
    {
        "analysis": """**CPCB Emission Compliance Report — Q3 FY2024**

**Reporting Period:** July 1 – September 30, 2024

**Regulatory Basis:** Environment (Protection) Act, 1986; Environment Protection Rules, 1986 — Schedule III Standards for Petroleum Refineries

---

**Emission Parameter Performance:**

| Parameter | CPCB Limit | Avg (Q3) | Max Reading | Compliance |
|---|---|---|---|---|
| SO₂ | 1,200 mg/Nm³ | 823 mg/Nm³ | 1,074 mg/Nm³ | ✅ PASS |
| NOₓ (NO + NO₂) | 120 mg/Nm³ | 109 mg/Nm³ | 119 mg/Nm³ | ⚠️ MARGINAL |
| CO | 250 mg/Nm³ | 87 mg/Nm³ | 143 mg/Nm³ | ✅ PASS |
| Particulate Matter | 150 mg/Nm³ | 39 mg/Nm³ | 67 mg/Nm³ | ✅ PASS |
| H₂S | 5 mg/Nm³ | 1.2 mg/Nm³ | 4.8 mg/Nm³ | ✅ PASS |
| Benzene | 1 mg/Nm³ | 0.3 mg/Nm³ | 0.7 mg/Nm³ | ✅ PASS |

**Key Achievement:** AI-driven optimization reduced SO₂ emissions by 18% vs. Q2, avoiding regulatory notice.
**NOₓ trend requires immediate attention** — see recommendations below.""",
        "recommendations": [
            AgentRecommendation(priority="high", action="File Q3 compliance report with CPCB using OCMMS portal — auto-fill data prepared from CEMS records", estimated_impact="Regulatory obligation — 30-day deadline approaching", timeline="Within 7 days"),
            AgentRecommendation(priority="high", action="Implement NOₓ combustion management protocol — reduce excess air, tune burner dampers across all fired heaters", estimated_impact="Bring NOₓ from 109 to <90 mg/Nm³ in Q4", timeline="2 weeks"),
            AgentRecommendation(priority="medium", action="Install low-NOₓ burners in H-101 during next planned shutdown — supports long-term compliance and carbon credits", estimated_impact="Permanent NOₓ reduction to <80 mg/Nm³, carbon credit value ~$45K/year", timeline="Next major turnaround"),
            AgentRecommendation(priority="low", action="Register for CPCB's Emission Trading Scheme (ETS) pilot — SO₂ surplus credits tradeable at ~₹400/tonne", estimated_impact="Potential revenue of ₹8.5 lakhs/year from SO₂ credits", timeline="Next quarter"),
        ],
        "confidence_score": 0.95,
        "decision_type": "digital",
        "workflow_category": "Business — Environmental Reporting",
    },
]


class ComplianceAgent:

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
            logger.warning(f"ComplianceAgent LLM call failed, falling back to demo: {e}")

        return self._run_demo(query, context, start_time)

    def _run_live(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        user_message = f"Query: {query}\n\nOperations Context: {context}"
        response_text = self.llm_service.invoke_sync(SYSTEM_PROMPT, user_message)
        elapsed_ms = int((time.time() - start_time) * 1000)
        return AgentQueryResponse(
            agent_name="Compliance Agent",
            analysis=response_text,
            recommendations=[AgentRecommendation(priority="high", action="Review full compliance analysis and act on findings", estimated_impact="See analysis", timeline="As specified")],
            confidence_score=0.93,
            decision_type="digital",
            workflow_category="Business — Regulatory Compliance",
            execution_time_ms=elapsed_ms,
            is_demo_mode=False,
        )

    def _run_demo(self, query: str, context: Dict[str, Any], start_time: float) -> AgentQueryResponse:
        q = query.lower()
        if any(k in q for k in ["fl-03", "fl03", "fence line", "fence-line", "benzene ambient", "ambient benzene"]):
            demo = DEMO_RESPONSES[2]
        elif any(k in q for k in ["cpcb", "report", "quarterly", "emission", "nox", "sox", "q3"]):
            demo = DEMO_RESPONSES[1]
        else:
            demo = DEMO_RESPONSES[0]
        elapsed_ms = int((time.time() - start_time) * 1000) + self._rng.randint(700, 1600)
        return AgentQueryResponse(
            agent_name="Compliance Agent",
            analysis=demo["analysis"],
            recommendations=demo["recommendations"],
            confidence_score=demo["confidence_score"],
            decision_type=demo["decision_type"],
            workflow_category=demo["workflow_category"],
            execution_time_ms=elapsed_ms,
            is_demo_mode=True,
        )
