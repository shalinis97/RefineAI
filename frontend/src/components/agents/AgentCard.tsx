import { Shield, Wrench, Zap, ClipboardCheck, Network, GitBranch } from 'lucide-react'
import { clsx } from 'clsx'
import type { AgentType } from '@/types'

export interface AgentConfig {
  id: AgentType
  name: string
  tagline: string
  description: string
  color: string
  gradient: string
  icon: React.ReactNode
  capabilities: string[]
  exampleQueries: string[]
}

export const AGENT_CONFIGS: AgentConfig[] = [
  {
    id: 'supervisor',
    name: 'Supervisor Agent',
    tagline: 'LangGraph Multi-Agent Orchestration',
    description: 'Auto-routes your query to the best specialist agent using LangGraph StateGraph with keyword-weighted intent classification.',
    color: 'text-info',
    gradient: 'from-info/20 to-transparent',
    icon: <GitBranch className="w-5 h-5" />,
    capabilities: ['Auto-routing', 'Intent classification', 'LangGraph orchestration', 'Multi-agent'],
    exampleQueries: [
      'CDU-001 temperature anomaly — assess safety hazard and schedule equipment maintenance inspection',
      'Fired heater fuel consumption is high and NOx is near CPCB limit — energy savings and compliance fix',
      'H2S toxic emergency at HDS — OSHA PSM safety violation and CPCB environmental penalty risk',
      'What is the catalyst coke deposition rate and regeneration cycle time for CRF-002 reformer?',
    ],
  },
  {
    id: 'safety',
    name: 'Safety Agent',
    tagline: 'Real-time Hazard Intelligence',
    description: 'Monitors 47 safety-critical sensors, detects anomalies, and generates OSHA PSM-compliant recommendations within 3 seconds.',
    color: 'text-danger',
    gradient: 'from-danger/20 to-transparent',
    icon: <Shield className="w-5 h-5" />,
    capabilities: ['Anomaly detection', 'Risk classification', 'Root cause analysis', 'OSHA compliance'],
    exampleQueries: [
      'CDU-001 temperature is showing 412°C, what should we do?',
      'H2S detected at 78 ppm in HDS off-gas — assess risk',
      'Give me a safety status overview of all units',
      'What is the crude oil sulfur content in Tank TK-201?',
    ],
  },
  {
    id: 'maintenance',
    name: 'Maintenance Agent',
    tagline: 'Predictive Equipment Intelligence',
    description: 'Predicts equipment failures 14–30 days in advance using vibration, temperature, and oil analysis data. Generates work orders automatically.',
    color: 'text-accent',
    gradient: 'from-accent/20 to-transparent',
    icon: <Wrench className="w-5 h-5" />,
    capabilities: ['RUL estimation', 'Work order generation', 'Spare parts recommendation', 'API 580 RBI'],
    exampleQueries: [
      'What is the health status of FCC main air blower?',
      'Show me the full fleet maintenance summary',
      'Which equipment needs attention in the next 2 weeks?',
      'What is the vibration trend for Crude Transfer Pump P-450?',
    ],
  },
  {
    id: 'energy',
    name: 'Energy Agent',
    tagline: 'Distillation Efficiency Optimizer',
    description: 'Identifies 8–12% energy savings through reflux optimization, heat integration analysis, and fired heater efficiency tuning.',
    color: 'text-warning',
    gradient: 'from-warning/20 to-transparent',
    icon: <Zap className="w-5 h-5" />,
    capabilities: ['Pinch analysis', 'Reflux optimization', 'Steam trap survey', 'ISO 50001 KPIs'],
    exampleQueries: [
      'How can we reduce energy consumption in CDU-001?',
      'What are today\'s energy KPIs vs target?',
      'Find heat integration opportunities in the distillation complex',
      'What is the steam balance for the CRF-001 reformer unit?',
    ],
  },
  {
    id: 'compliance',
    name: 'Compliance Agent',
    tagline: 'Regulatory Intelligence Monitor',
    description: 'Tracks CPCB, OSHA, and EPA compliance in real-time. Generates automated quarterly emission reports and penalty risk alerts.',
    color: 'text-success',
    gradient: 'from-success/20 to-transparent',
    icon: <ClipboardCheck className="w-5 h-5" />,
    capabilities: ['CPCB/EPA monitoring', 'NOₓ/SO₂ tracking', 'Automated reporting', 'MOC compliance'],
    exampleQueries: [
      'What is our current compliance status across all parameters?',
      'Generate the Q3 CPCB emission compliance report',
      'Are there any MOC records overdue for closure?',
      'What is the benzene concentration at fence line monitor FL-03?',
    ],
  },
]

interface Props {
  agent: AgentConfig
  isSelected: boolean
  onClick: () => void
}

export function AgentCard({ agent, isSelected, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      className={clsx(
        'w-full text-left p-4 rounded-lg border transition-all duration-200',
        isSelected
          ? 'border-accent bg-accent-subtle shadow-glow'
          : 'card card-hover border-border hover:border-border-light'
      )}
    >
      <div className="flex items-start gap-3 mb-3">
        <div className={clsx(
          'w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0',
          isSelected ? 'bg-accent text-white' : `bg-surface-3 ${agent.color}`
        )}>
          {agent.icon}
        </div>
        <div>
          <div className={clsx('text-sm font-semibold', isSelected ? 'text-accent-light' : 'text-text-primary')}>
            {agent.name}
          </div>
          <div className="text-[11px] text-text-muted">{agent.tagline}</div>
        </div>
      </div>

      <p className="text-xs text-text-secondary leading-relaxed mb-3 line-clamp-2">
        {agent.description}
      </p>

      <div className="flex flex-wrap gap-1">
        {agent.capabilities.slice(0, 3).map((cap) => (
          <span key={cap} className="text-[10px] px-1.5 py-0.5 rounded bg-surface-3 text-text-muted border border-border">
            {cap}
          </span>
        ))}
      </div>
    </button>
  )
}

export function SupervisorCard({ isSelected, onClick }: { isSelected: boolean; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      className={clsx(
        'w-full text-left p-4 rounded-lg border transition-all duration-200',
        isSelected
          ? 'border-info bg-info-subtle shadow-glow'
          : 'card card-hover border-border'
      )}
    >
      <div className="flex items-center gap-3">
        <div className={clsx(
          'w-9 h-9 rounded-lg flex items-center justify-center',
          isSelected ? 'bg-info text-white' : 'bg-surface-3 text-info'
        )}>
          <Network className="w-5 h-5" />
        </div>
        <div>
          <div className={clsx('text-sm font-semibold', isSelected ? 'text-info' : 'text-text-primary')}>
            Supervisor (Auto-Route)
          </div>
          <div className="text-[11px] text-text-muted">LangGraph multi-agent orchestration</div>
        </div>
      </div>
    </button>
  )
}
