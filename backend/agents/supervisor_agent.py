"""
Supervisor Agent — LangGraph StateGraph-based multi-agent orchestrator.
Routes queries to one specialist agent, or coordinates multiple agents for
cross-domain queries. Returns a "data not available" response when no domain
matches.
"""
import time
import logging
from typing import Any, Literal, TypedDict
from models.schemas import AgentQueryResponse, AgentRecommendation

logger = logging.getLogger(__name__)


# ── LangGraph State ───────────────────────────────────────────────────────────

class RefineAIState(TypedDict):
    query: str
    context: dict
    routed_agents: list      # e.g. ["safety"], ["safety","maintenance"], ["no_data"]
    routed_to: str           # human-readable label shown in UI
    routing_reason: str
    result: Any


# ── Keyword Routing ───────────────────────────────────────────────────────────

AGENT_KEYWORDS = {
    "safety": [
        "safety", "hazard", "risk", "alarm", "alert", "h2s", "hydrogen sulfide",
        "explosion", "fire", "leak", "toxic", "evacuation", "emergency", "psi",
        "temperature spike", "pressure high", "dangerous", "osha", "psmthreat",
        "anomaly", "sensor", "critical", "shutdown", "scba",
    ],
    "maintenance": [
        "maintenance", "repair", "failure", "bearing", "vibration", "pump",
        "compressor", "equipment", "breakdown", "wear", "inspection", "mtbf",
        "work order", "overhaul", "lubrication", "seal", "impeller", "motor",
        "health score", "downtime", "unplanned", "turnaround",
    ],
    "energy": [
        "energy", "power", "consumption", "efficiency", "fuel", "gas", "steam",
        "heat", "thermal", "reflux", "reboiler", "optimization", "savings",
        "mw", "gj", "kwh", "carbon", "co2", "emission", "fired heater",
        "distillation", "electricity", "cost reduction",
    ],
    "compliance": [
        "compliance", "regulation", "regulatory", "permit", "violation", "epa",
        "osha", "cpcb", "moef", "audit", "reporting", "nox", "sox", "pm2.5",
        "environmental", "legal", "iso 14001", "penalty", "fine", "deadline",
        "emission report", "ets", "carbon credit", "psm",
    ],
}

MULTI_AGENT_THRESHOLD = 2  # both agents need ≥ this many keyword hits


def classify_intent(query: str) -> tuple[list, str]:
    """
    Returns (agent_list, reason).
    - Single agent  → ["safety"]
    - Multi-agent   → ["safety", "maintenance"]
    - No match      → ["no_data"]
    """
    q = query.lower()
    scores: dict = {agent: 0 for agent in AGENT_KEYWORDS}

    for agent, keywords in AGENT_KEYWORDS.items():
        for kw in keywords:
            if kw in q:
                scores[agent] += 1

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    top_score = ranked[0][1]

    if top_score == 0:
        return ["no_data"], "No domain keywords matched — data not available in connected sources"

    # Multi-agent: top 2 domains each have ≥ MULTI_AGENT_THRESHOLD hits
    if len(ranked) >= 2 and ranked[0][1] >= MULTI_AGENT_THRESHOLD and ranked[1][1] >= MULTI_AGENT_THRESHOLD:
        agents = [ranked[0][0], ranked[1][0]]
        kws0 = [kw for kw in AGENT_KEYWORDS[agents[0]] if kw in q][:2]
        kws1 = [kw for kw in AGENT_KEYWORDS[agents[1]] if kw in q][:2]
        reason = (
            f"Cross-domain query — {agents[0].title()} Agent "
            f"({', '.join(kws0)}, score {ranked[0][1]}) + "
            f"{agents[1].title()} Agent ({', '.join(kws1)}, score {ranked[1][1]})"
        )
        return agents, reason

    # Single agent
    best = ranked[0][0]
    kws = [kw for kw in AGENT_KEYWORDS[best] if kw in q][:3]
    reason = f"Matched {top_score} keyword(s) for {best} agent: {', '.join(kws)}"
    return [best], reason


# ── Multi-Agent Demo Responses ────────────────────────────────────────────────

MULTI_AGENT_DEMO_RESPONSES: dict = {
    # Safety + Maintenance (sorted combo key)
    "maintenance+safety": {
        "analysis": """## Multi-Agent Analysis: Safety Agent + Maintenance Agent

**[Safety Agent]** — CDU-001 Temperature Anomaly & Hazard Assessment

CDU-001 is operating at **412°C**, exceeding the design safe limit of 385°C by 7.3% (2.8σ above the 30-day rolling mean of 382°C ± 10.7°C). Classification: **HIGH SEVERITY — Thermal runaway precursor**.

Root cause probabilities: feed rate surge (68%), heat exchanger fouling (22%), control valve fault (10%). Regulatory reference: OSHA 29 CFR 1910.119(e) — immediate action required when operating limits are exceeded.

---

**[Maintenance Agent]** — Equipment Health & Predictive Analysis

The temperature exceedance directly implicates heat exchanger train **E-101A/B**:
- Last tube cleaning: **112 days ago** (design interval: 90 days — overdue by 22 days)
- E-101A fouling factor has been trending above design threshold for 14 days
- Fouling root cause would require an additional 3.2 MW from fired heater H-101

FCC MAB-001 blower is also at **61/100 health score (WARNING)** — bearing replacement due within 14 days. This is a separate but concurrent priority.

---

**Coordinated Action Plan**

Both agents converge on E-101A/B fouling as the likely root cause. The safety team must reduce feed rate immediately while the maintenance team schedules a borescope inspection within 48 hours to confirm. These two actions work in parallel — not in sequence.""",
        "recommendations": [
            AgentRecommendation(priority="immediate", action="Reduce CDU-001 crude feed rate by 15% — notify Board Operator and shift supervisor (Safety Agent)", estimated_impact="Temperature reduction of ~18°C within 20 minutes", timeline="0–5 minutes"),
            AgentRecommendation(priority="immediate", action="Verify TIC-1042 control valve position in DCS — rule out instrumentation fault before blaming fouling (Safety Agent)", estimated_impact="Confirms or eliminates instrument failure as root cause", timeline="0–10 minutes"),
            AgentRecommendation(priority="high", action="Schedule borescope inspection of E-101A/B heat exchanger — confirm fouling hypothesis (Maintenance Agent)", estimated_impact="Identifies root cause, prevents recurrence; $120K savings vs. unplanned shutdown", timeline="24–48 hours"),
            AgentRecommendation(priority="high", action="Escalate FCC MAB-001 bearing replacement to next available maintenance window — bearing RUL estimated 18–22 days (Maintenance Agent)", estimated_impact="Avoids $2.4M unplanned FCC shutdown", timeline="Within 14 days"),
        ],
        "confidence_score": 0.89,
        "decision_type": "hybrid",
        "workflow_category": "Operations — Safety + Predictive Maintenance",
        "agent_name": "Safety Agent + Maintenance Agent",
    },

    # Energy + Compliance (sorted combo key)
    "compliance+energy": {
        "analysis": """## Multi-Agent Analysis: Energy Agent + Compliance Agent

**[Energy Agent]** — Fired Heater Performance Assessment

Fired heaters H-101 and H-102 are operating at **28% excess air** (stack O₂: 5.2%), well above the optimal 15% (stack O₂: 3.0%). This wastes **0.9 MW = $505K/year**.

Additionally, CDU-001 reflux ratio is sub-optimal at 2.8:1 (optimal: 2.4:1), adding 1.1 MW of unnecessary reboiler duty. Combined identified savings: **2.0 MW = $1.1M/year**.

---

**[Compliance Agent]** — NOₓ Emission & Regulatory Status

NOₓ is currently at **118 mg/Nm³** — only **1.7% margin** from the CPCB limit of 120 mg/Nm³. At the current increasing trend of 0.8 mg/Nm³/week, exceedance is projected in **2–3 weeks**.

If CPCB limit is breached, mandatory actions include: emergency notification, corrective action report within 15 days, and potential consent condition review.

---

**Key Insight: One Fix, Two Problems Solved**

The excess combustion air in H-101/H-102 is the **single root cause** of both the energy waste and the NOₓ exceedance risk. Reducing excess air from 28% → 17% will simultaneously:
- Save **0.9 MW** ($505K/year)
- Reduce NOₓ by **~18%** (118 → ~97 mg/Nm³) — restoring a comfortable 19% compliance margin

This is the rarest kind of finding: a single operational adjustment that improves both cost and compliance.""",
        "recommendations": [
            AgentRecommendation(priority="immediate", action="Reduce excess combustion air in H-101/H-102 from 28% to 17% — adjust damper position, verify CO in stack < 100 ppm (Energy + Compliance joint action)", estimated_impact="$505K/year energy savings + NOₓ drops from 118 → 97 mg/Nm³ (restores 19% CPCB margin)", timeline="0–4 hours"),
            AgentRecommendation(priority="high", action="Reduce CDU-001 reflux ratio from 2.8:1 to 2.45:1 in DCS — monitor product specs hourly for 48 hrs (Energy Agent)", estimated_impact="$620K/year additional savings", timeline="Today"),
            AgentRecommendation(priority="medium", action="Submit NOₓ trend analysis and corrective action plan to CPCB proactively — demonstrates compliance diligence before any breach (Compliance Agent)", estimated_impact="Avoids potential enforcement action, demonstrates good faith", timeline="Within 5 business days"),
            AgentRecommendation(priority="low", action="Update ISO 50001 energy baseline model to capture excess air reduction — document co-benefit of energy + emissions improvement (Energy Agent)", estimated_impact="ISO 50001 Clause 6.3 compliance, supports sustainability reporting", timeline="Monthly energy review"),
        ],
        "confidence_score": 0.91,
        "decision_type": "hybrid",
        "workflow_category": "Operations — Energy Efficiency + Regulatory Compliance",
        "agent_name": "Energy Agent + Compliance Agent",
    },

    # Safety + Compliance (sorted combo key)
    "compliance+safety": {
        "analysis": """## Multi-Agent Analysis: Safety Agent + Compliance Agent

**[Safety Agent]** — H2S Emergency Assessment

H2S sensor HS-4401 is reading **78 ppm** — above the IDLH (Immediately Dangerous to Life and Health) threshold of **50 ppm** (NIOSH). Personnel evacuation protocol must be considered for Zone HDS-W14.

Root cause: amine scrubber breakthrough (DEA circulation pump P-301 likely at low flow — 71% probability). This is the **third occurrence in 14 days**, indicating a systemic amine system issue that has not been root-cause resolved.

---

**[Compliance Agent]** — Mandatory Regulatory Notification Requirements

This H2S event triggers **multiple simultaneous regulatory obligations**:

1. **OSHA 29 CFR 1910.119(m) — PSM Incident Investigation**: Must be initiated within 24 hours; written report required within 30 days
2. **CPCB Environment Protection Act, Section 7**: Emergency notification required if H2S release could affect fence line ambient air quality — check FL-01 and FL-02 monitor readings immediately
3. **OSHA 300 Log**: Recordable if any personnel require medical evaluation or treatment
4. **Amine System PSM Review**: Third recurrence in 14 days likely triggers PHA revalidation requirement under OSHA PSM (29 CFR 1910.119(e))

Current amine scrubber is a PSM-covered process. Repeated breakthrough events may indicate a systemic process safety gap requiring Management of Change documentation.

---

**Dual-Track Immediate Response**

The Safety and Compliance actions must run **in parallel**, not sequentially. The emergency response does not wait for the regulatory notification — both happen at the same time.""",
        "recommendations": [
            AgentRecommendation(priority="immediate", action="Sound H2S alarm — notify Safety Coordinator — verify SCBA availability for all personnel in Zone HDS-W14 (Safety Agent)", estimated_impact="Life safety — prevents H2S exposure incidents", timeline="Immediate"),
            AgentRecommendation(priority="immediate", action="Notify CPCB Emergency Coordinator and initiate PSM Incident Investigation log — both actions within 1 hour of detection (Compliance Agent)", estimated_impact="Regulatory compliance with mandatory notification; avoids late-reporting penalty", timeline="Within 1 hour"),
            AgentRecommendation(priority="high", action="Check DEA amine pump P-301A/B flow rate (design: 450 m³/hr) — restore scrubbing efficiency (Safety Agent)", estimated_impact="Restores H2S scrubbing within 15 minutes if pump issue confirmed", timeline="0–15 minutes"),
            AgentRecommendation(priority="high", action="Initiate formal Root Cause Analysis for third H2S recurrence — open Management of Change record for amine system review (Compliance Agent)", estimated_impact="Closes OSHA PSM 30-day reporting requirement; prevents future events", timeline="Within 30 days"),
        ],
        "confidence_score": 0.93,
        "decision_type": "hybrid",
        "workflow_category": "Operations — Emergency Response + Regulatory Compliance",
        "agent_name": "Safety Agent + Compliance Agent",
    },
}


# ── Graph Nodes ───────────────────────────────────────────────────────────────

def route_node(state: RefineAIState) -> RefineAIState:
    """Classify query and determine which agent(s) to route to."""
    logger.info("━━━ [LangGraph] STEP 1 — route_node: classifying intent ━━━")
    logger.info(f"  Query: \"{state['query'][:80]}{'...' if len(state['query']) > 80 else ''}\"")
    agents, reason = classify_intent(state["query"])
    label = " + ".join(f"{a.title()} Agent" for a in agents) if agents[0] != "no_data" else "No Data"
    logger.info(f"  → Routed to: [{label.upper()}]")
    logger.info(f"  → Reason:    {reason}")
    return {**state, "routed_agents": agents, "routed_to": label, "routing_reason": reason}


def safety_node(state: RefineAIState) -> RefineAIState:
    logger.info("━━━ [LangGraph] STEP 2 — safety_node: executing Safety Agent ━━━")
    from agents.safety_agent import SafetyAgent
    result = SafetyAgent().run(state["query"], state["context"])
    logger.info(f"  ✓ Safety Agent done | confidence={result.confidence_score:.0%} | demo={result.is_demo_mode}")
    return {**state, "result": result.model_dump()}


def maintenance_node(state: RefineAIState) -> RefineAIState:
    logger.info("━━━ [LangGraph] STEP 2 — maintenance_node: executing Maintenance Agent ━━━")
    from agents.maintenance_agent import MaintenanceAgent
    result = MaintenanceAgent().run(state["query"], state["context"])
    logger.info(f"  ✓ Maintenance Agent done | confidence={result.confidence_score:.0%} | demo={result.is_demo_mode}")
    return {**state, "result": result.model_dump()}


def energy_node(state: RefineAIState) -> RefineAIState:
    logger.info("━━━ [LangGraph] STEP 2 — energy_node: executing Energy Agent ━━━")
    from agents.energy_agent import EnergyAgent
    result = EnergyAgent().run(state["query"], state["context"])
    logger.info(f"  ✓ Energy Agent done | confidence={result.confidence_score:.0%} | demo={result.is_demo_mode}")
    return {**state, "result": result.model_dump()}


def compliance_node(state: RefineAIState) -> RefineAIState:
    logger.info("━━━ [LangGraph] STEP 2 — compliance_node: executing Compliance Agent ━━━")
    from agents.compliance_agent import ComplianceAgent
    result = ComplianceAgent().run(state["query"], state["context"])
    logger.info(f"  ✓ Compliance Agent done | confidence={result.confidence_score:.0%} | demo={result.is_demo_mode}")
    return {**state, "result": result.model_dump()}


def multi_agent_node(state: RefineAIState) -> RefineAIState:
    """Call two specialist agents and combine their analyses."""
    agents = state["routed_agents"]
    combo_key = "+".join(sorted(agents))
    node_start = time.time()
    logger.info(f"━━━ [LangGraph] STEP 2 — multi_agent_node: calling [{' + '.join(a.upper() for a in agents)}] ━━━")

    from services.llm_service import get_llm_service
    llm = get_llm_service()

    if llm.is_demo_mode:
        demo = MULTI_AGENT_DEMO_RESPONSES.get(combo_key, list(MULTI_AGENT_DEMO_RESPONSES.values())[0])
        recs = demo["recommendations"]
        result = AgentQueryResponse(
            agent_name=demo["agent_name"],
            analysis=demo["analysis"],
            recommendations=recs,
            confidence_score=demo["confidence_score"],
            decision_type=demo["decision_type"],
            workflow_category=demo["workflow_category"],
            execution_time_ms=int((time.time() - node_start) * 1000),
            is_demo_mode=True,
        )
        logger.info(f"  ✓ Multi-agent done (demo) | agents={agents} | confidence={result.confidence_score:.0%}")
        return {**state, "result": result.model_dump()}

    # Live mode: call both agents and merge
    agent_map = {
        "safety": __import__("agents.safety_agent", fromlist=["SafetyAgent"]).SafetyAgent,
        "maintenance": __import__("agents.maintenance_agent", fromlist=["MaintenanceAgent"]).MaintenanceAgent,
        "energy": __import__("agents.energy_agent", fromlist=["EnergyAgent"]).EnergyAgent,
        "compliance": __import__("agents.compliance_agent", fromlist=["ComplianceAgent"]).ComplianceAgent,
    }
    results = []
    for a in agents:
        r = agent_map[a]().run(state["query"], state["context"])
        results.append(r)
        logger.info(f"  ✓ {a.title()} Agent done | confidence={r.confidence_score:.0%}")

    combined_analysis = "\n\n---\n\n".join(
        f"**[{r.agent_name}]**\n\n{r.analysis}" for r in results
    )
    combined_recs = [rec for r in results for rec in r.recommendations]
    avg_confidence = round(sum(r.confidence_score for r in results) / len(results), 3)
    agent_label = " + ".join(r.agent_name for r in results)

    result = AgentQueryResponse(
        agent_name=agent_label,
        analysis=f"## Multi-Agent Analysis: {agent_label}\n\n{combined_analysis}",
        recommendations=combined_recs,
        confidence_score=avg_confidence,
        decision_type="hybrid",
        workflow_category="Multi-Agent Coordination",
        execution_time_ms=int((time.time() - node_start) * 1000),
        is_demo_mode=False,
    )
    return {**state, "result": result.model_dump()}


def no_data_node(state: RefineAIState) -> RefineAIState:
    """Return a structured 'data not available' response."""
    node_start = time.time()
    logger.info("━━━ [LangGraph] STEP 2 — no_data_node: no domain match found ━━━")
    result = AgentQueryResponse(
        agent_name="Supervisor Agent",
        analysis="""**Data Not Available — Query Outside Connected Data Sources**

The query did not match any monitored domain (Safety, Maintenance, Energy, or Compliance) in the RefineAI connected process historian, CMMS, LIMS, or CEMS databases.

**What was checked:**
- Safety domain: No sensor anomaly, hazard, or H2S keywords detected
- Maintenance domain: No equipment, vibration, or work order keywords detected
- Energy domain: No consumption, efficiency, or fired heater keywords detected
- Compliance domain: No regulatory, CPCB, NOₓ, or permit keywords detected

**Possible reasons:**
- The query refers to data outside the current scope (e.g., historical archives, external databases, or engineering studies not integrated with RefineAI)
- The query may use non-standard terminology — try rephrasing with process-specific keywords
- The requested data may reside in a standalone system (e.g., lab LIMS, engineering database, ERP)

**Suggestion:** Rephrase using domain-specific terms like "CDU temperature", "blower vibration", "NOₓ emissions", or "energy consumption" — or contact the relevant department directly.""",
        recommendations=[
            AgentRecommendation(
                priority="low",
                action="Rephrase the query using process-specific keywords (e.g., equipment tag, sensor type, regulatory parameter) and try again",
                estimated_impact="Enables the supervisor to route to the correct specialist agent",
                timeline="Immediate"
            ),
            AgentRecommendation(
                priority="low",
                action="Contact the relevant department (Process Engineering, Maintenance, Environment) if the data is held outside connected systems",
                estimated_impact="Direct access to the requested information",
                timeline="As needed"
            ),
        ],
        confidence_score=0.10,
        decision_type="digital",
        workflow_category="Supervisor — Data Not Available",
        execution_time_ms=int((time.time() - node_start) * 1000),
        is_demo_mode=True,
    )
    logger.info("  ✓ no_data_node done — returning data-not-available response")
    return {**state, "result": result.model_dump()}


def decide_agent(state: RefineAIState) -> str:
    agents = state["routed_agents"]
    logger.info(f"━━━ [LangGraph] EDGE — decide_agent: dispatching to [{state['routed_to'].upper()}] ━━━")
    if agents[0] == "no_data":
        return "no_data"
    if len(agents) >= 2:
        return "multi_agent"
    return agents[0]


# ── Graph Construction ────────────────────────────────────────────────────────

def build_supervisor_graph():
    """Build and compile the LangGraph StateGraph."""
    from langgraph.graph import StateGraph, END

    graph = StateGraph(RefineAIState)
    graph.add_node("route", route_node)
    graph.add_node("safety", safety_node)
    graph.add_node("maintenance", maintenance_node)
    graph.add_node("energy", energy_node)
    graph.add_node("compliance", compliance_node)
    graph.add_node("multi_agent", multi_agent_node)
    graph.add_node("no_data", no_data_node)

    graph.set_entry_point("route")

    graph.add_conditional_edges(
        "route",
        decide_agent,
        {
            "safety": "safety",
            "maintenance": "maintenance",
            "energy": "energy",
            "compliance": "compliance",
            "multi_agent": "multi_agent",
            "no_data": "no_data",
        },
    )

    for node in ["safety", "maintenance", "energy", "compliance", "multi_agent", "no_data"]:
        graph.add_edge(node, END)

    return graph.compile()


# ── Supervisor Agent Class ────────────────────────────────────────────────────

class SupervisorAgent:
    """LangGraph StateGraph orchestrator with single-agent, multi-agent, and no-data routing."""

    def __init__(self):
        self._graph = build_supervisor_graph()
        logger.info("SupervisorAgent initialized — LangGraph: enabled")
        logger.info("  Graph nodes: route → (safety | maintenance | energy | compliance | multi_agent | no_data) → END")

    def orchestrate(self, query: str, context: dict = None) -> dict:
        context = context or {}
        start = time.time()

        logger.info("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        logger.info("[LangGraph] Graph invocation START")

        initial_state: RefineAIState = {
            "query": query,
            "context": context,
            "routed_agents": [],
            "routed_to": "",
            "routing_reason": "",
            "result": None,
        }

        final_state = self._graph.invoke(initial_state)

        elapsed_ms = int((time.time() - start) * 1000)
        logger.info(f"[LangGraph] Graph invocation END — total {elapsed_ms}ms")
        logger.info("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

        return {
            "routed_to": final_state["routed_to"],
            "routing_reason": final_state["routing_reason"],
            "response": final_state["result"],
            "total_execution_ms": elapsed_ms,
        }


# ── Convenience function ──────────────────────────────────────────────────────

def run_agent_query(agent_type: str, query: str, context: dict = None) -> dict:
    """Run a specific agent directly. Used by /api/agents/query endpoint."""
    from agents.safety_agent import SafetyAgent
    from agents.maintenance_agent import MaintenanceAgent
    from agents.energy_agent import EnergyAgent
    from agents.compliance_agent import ComplianceAgent

    context = context or {}
    agents_map = {
        "safety": SafetyAgent,
        "maintenance": MaintenanceAgent,
        "energy": EnergyAgent,
        "compliance": ComplianceAgent,
    }

    if agent_type == "supervisor":
        return SupervisorAgent().orchestrate(query, context)

    AgentClass = agents_map.get(agent_type)
    if not AgentClass:
        raise ValueError(f"Unknown agent type: {agent_type}")

    return AgentClass().run(query, context).model_dump()
