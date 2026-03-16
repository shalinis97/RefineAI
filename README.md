# RefineAI — AI-First Operating System for Oil & Gas Refinery Operations

> **Enterprise-grade multi-agent AI platform** for safety monitoring, predictive maintenance, energy optimization, and regulatory compliance in petroleum refineries.

---

## What is RefineAI?

Refineries are among the most data-rich, safety-critical industrial environments on earth — 400–800 sensors generating readings every second, operators making 500+ decisions per shift, and 200+ regulatory parameters tracked continuously. A single unplanned shutdown can cost **$2M+ per day**.

RefineAI turns raw sensor data into structured, actionable intelligence in under 3 seconds using a LangGraph-powered multi-agent AI system. Five specialized agents — Safety, Maintenance, Energy, Compliance, and a Supervisor orchestrator — work independently or in concert to answer complex cross-domain queries that would previously require coordination across multiple departments.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│         React 18 + Vite + TypeScript + TailwindCSS           │
│   Dashboard · AI Agents · Workflows · Analytics · Reports    │
└───────────────────────────┬──────────────────────────────────┘
                            │  Axios + React Query (v5)
┌───────────────────────────▼──────────────────────────────────┐
│                  FastAPI  (Python 3.12)                       │
│     /api/analytics   /api/workflows   /api/agents            │
└──────────────┬────────────────────────┬──────────────────────┘
               │                        │
  ┌────────────▼──────────┐  ┌──────────▼───────────────────┐
  │  SQLite · SQLAlchemy   │  │  LangGraph  StateGraph        │
  │  AgentExecution table  │  │                               │
  │  (live analytics)      │  │  Supervisor  ──► Safety       │
  └────────────────────────┘  │             ──► Maintenance   │
                              │             ──► Energy        │
                              │             ──► Compliance    │
                              │             ──► Multi-Agent   │
                              │             ──► No-Data       │
                              │                               │
                              │  OpenAI GPT-4o / Claude       │
                              │  (Demo mode — no key needed)  │
                              └───────────────────────────────┘
```

### LangGraph Orchestration

The Supervisor Agent uses a 7-node `StateGraph` with keyword-weighted intent classification:

| Routing outcome | Condition |
|---|---|
| Single agent | Top domain scores ≥ 1 keyword hit |
| `multi_agent` node | Top **2** domains both score ≥ 2 hits → calls both, merges analysis |
| `no_data` node | All domain scores = 0 → structured "not available" response |

Cross-domain examples handled natively:
- **Safety + Maintenance** — CDU-001 temperature anomaly + equipment inspection scheduling
- **Energy + Compliance** — Fired heater excess air wastes fuel and risks NOₓ limit breach (one fix, two problems)
- **Safety + Compliance** — H2S emergency with simultaneous OSHA PSM and CPCB notification requirements

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+

### Backend

```bash
cd backend

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

venv/bin/pip install -r requirements.txt

cp .env.example .env
# Add OPENAI_API_KEY or ANTHROPIC_API_KEY — or leave blank for Demo Mode

uvicorn main:app --reload --port 8000
```

- API: `http://localhost:8000`
- Interactive docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

- App: `http://localhost:5173`

---

## Pages & Features

### Operations Dashboard
- **4 live KPI cards** — Active Alerts (with CRITICAL count), Energy Efficiency, Equipment Health score, Compliance Score
- **Live Sensor Feed** — CDU-001 temperature + H₂S (ppm) over last 12 hours, auto-refreshes every 10s with anomaly detection
- **Live Alerts Feed** — Real-time CRITICAL / WARNING / INFO feed from all agents
- **AI Workflow Status** — 10 workflows displayed inline, color-coded by category and status

### AI Agent Console
Five agents selectable from a sidebar, each with a full chat interface:

| Agent | Capability | Example query |
|---|---|---|
| **Supervisor** | Auto-routes to best agent(s) via LangGraph | "CDU-001 anomaly — assess safety and schedule maintenance" |
| **Safety** | Hazard detection · OSHA PSM compliance | "H2S at 78 ppm in HDS — assess risk" |
| **Maintenance** | Predictive failure · RUL estimation · work orders | "What is the health of FCC main air blower?" |
| **Energy** | Reflux optimization · heat integration · ISO 50001 | "How can we reduce CDU-001 energy consumption?" |
| **Compliance** | CPCB/EPA/OSHA monitoring · emission reporting | "Generate the Q3 CPCB emission compliance report" |

Each agent response includes: markdown analysis, prioritized recommendations, confidence score, decision type, and execution time.

### Workflows
- All 10 AI workflows with expandable detail panels
- Metrics, AI implementation approach, data sources, decision type (digital vs. physical)
- Filter by category and workflow type

### Analytics
- **Energy Consumption Trend** — 30-day area chart, actual vs. AI-optimized baseline (MW)
- **Alert Frequency** — Bar chart of AI-classified incidents by type
- **Equipment Health Matrix** — Health scores for all refinery units (color-coded: good/warning/critical)
- **Agent Execution Distribution** — Live pie chart from `AgentExecution` DB table, updates every 10s

### Reports
- Full LLM Assignment Report and Capstone Project Report rendered in-app
- Browser print / PDF export

---

## The 10 AI Workflows

| # | Workflow | Category | Type |
|---|---|---|---|
| 1 | Real-time Safety Anomaly Detection | Operations | Execution |
| 2 | Predictive Equipment Maintenance | Infrastructure | Efficiency |
| 3 | Energy Optimization in Distillation | Operations | Efficiency |
| 4 | Regulatory Compliance Monitoring | Business | Execution |
| 5 | Crude Oil Quality Assessment | Customer | Execution |
| 6 | Supply Chain Demand Forecasting | Business | Expansion |
| 7 | Emergency Shutdown Prediction | Operations | Exception |
| 8 | Workforce Safety Training Personalization | Customer | Efficiency |
| 9 | Carbon Emission Monitoring | Sustainability | Execution |
| 10 | Refinery Throughput Optimization | Operations | Expansion |

---

## Demo Mode

No API key? No problem. RefineAI ships with fully pre-crafted demo responses for every agent and query type — realistic refinery scenarios with actual sensor values, regulatory citations, and cost figures. The header shows a **Demo Mode** badge when active.

To switch to live LLM responses, add to `.env`:

```env
OPENAI_API_KEY=your_key_here
# or
ANTHROPIC_API_KEY=your_key_here
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, TypeScript, TailwindCSS |
| Charts | Recharts (area, bar, pie, line) |
| State / Data Fetching | @tanstack/react-query v5, Axios |
| UI Primitives | Radix UI, Lucide icons, Sonner toasts |
| Backend | FastAPI, Python 3.12, Uvicorn |
| AI Orchestration | LangGraph 0.5.4 (StateGraph), LangChain Core 0.3 |
| LLM Providers | OpenAI GPT-4o · Anthropic Claude (configurable) |
| Database | SQLite (dev) · PostgreSQL-compatible (prod) |
| ORM / Validation | SQLAlchemy 2.0, Pydantic v2 |

---

## API Reference

```
GET  /health                          System health + LLM provider status
GET  /api/analytics/dashboard         Live KPI metrics (DB-enriched)
GET  /api/analytics/sensors           24h sensor time series (48 data points)
GET  /api/analytics/full              Full analytics — energy, alerts, equipment, agent usage
GET  /api/workflows                   All 10 workflows
GET  /api/workflows/{id}              Single workflow detail
GET  /api/workflows/alerts/recent     Recent unresolved alerts
POST /api/agents/query                Query a specific agent directly
POST /api/agents/orchestrate          Supervisor: LangGraph multi-agent routing
GET  /api/agents/status               LLM provider + demo mode status
GET  /api/reports/llm-assignment      LLM assignment report (markdown)
GET  /api/reports/capstone            Capstone project report (markdown)
```

---

## Project Structure

```
refineai/
├── backend/
│   ├── main.py                    # FastAPI app, CORS, startup seed
│   ├── agents/
│   │   ├── supervisor_agent.py    # LangGraph StateGraph orchestrator (7 nodes)
│   │   ├── safety_agent.py        # Hazard detection · OSHA PSM
│   │   ├── maintenance_agent.py   # Predictive maintenance · RUL
│   │   ├── energy_agent.py        # Energy optimization · ISO 50001
│   │   └── compliance_agent.py    # CPCB · EPA · emission tracking
│   ├── api/
│   │   ├── agents.py              # /api/agents endpoints
│   │   ├── analytics.py           # /api/analytics endpoints
│   │   ├── workflows.py           # /api/workflows endpoints
│   │   └── reports.py             # /api/reports endpoints
│   ├── models/
│   │   ├── database.py            # SQLAlchemy models + AgentExecution table
│   │   └── schemas.py             # Pydantic v2 request/response schemas
│   ├── services/
│   │   ├── llm_service.py         # OpenAI / Anthropic client + demo fallback
│   │   ├── simulation_service.py  # Realistic sensor + analytics data generation
│   │   └── workflow_service.py    # Workflow CRUD + alert management
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/
│       │   ├── dashboard/         # KPICards, SensorChart, AlertsFeed, WorkflowStatus
│       │   └── agents/            # AgentCard, AgentChat
│       ├── pages/                 # Dashboard, Agents, Workflows, Analytics, Reports
│       ├── hooks/                 # useAgents, useWorkflows (React Query)
│       ├── lib/api.ts             # Axios API client
│       └── types/index.ts         # TypeScript types
├── docs/                          # Academic reports + supplementary docs
├── langgraph_stategraph.png       # LangGraph StateGraph diagram
└── langgraph_orchestration.png    # Full orchestration flow diagram
```

---

## Documentation

| Document | Location |
|---|---|
| LLM Assignment Report | `docs/LLM_Assignment_Report.md` · also rendered in-app |
| Capstone Project Report | `docs/Capstone_Report.md` · also rendered in-app |
| ROI Analysis | `docs/ROI_Analysis.md` |
| Product Roadmap | `docs/Product_Roadmap.md` |
| Patent Brief | `docs/Patent_Brief.md` |
| LangGraph StateGraph | `langgraph_stategraph.png` |

---

*RefineAI v1.0 · Built with LangGraph, FastAPI, and React*
