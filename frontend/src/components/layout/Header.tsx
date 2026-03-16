import { useLocation } from 'react-router-dom'
import { Bell, RefreshCw, Cpu } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { fetchAgentStatus } from '@/lib/api'
import { clsx } from 'clsx'

const PAGE_TITLES: Record<string, { title: string; subtitle: string }> = {
  '/': { title: 'Operations Dashboard', subtitle: 'Real-time monitoring across all refinery units' },
  '/agents': { title: 'AI Agent Console', subtitle: 'Multi-agent LangGraph orchestration' },
  '/workflows': { title: 'Workflow Intelligence', subtitle: '10 AI-powered operational workflows' },
  '/analytics': { title: 'Analytics & Insights', subtitle: 'Deep-dive performance metrics' },
  '/reports': { title: 'Reports', subtitle: 'LLM Assignment & Capstone Project documentation' },
}

export function Header() {
  const { pathname } = useLocation()
  const page = PAGE_TITLES[pathname] ?? { title: 'RefineAI', subtitle: '' }

  const { data: agentStatus } = useQuery({
    queryKey: ['agent-status'],
    queryFn: fetchAgentStatus,
    staleTime: 60_000,
  })

  const isDemoMode = agentStatus?.demo_mode ?? true

  return (
    <header className="h-16 bg-surface/80 backdrop-blur border-b border-border flex items-center justify-between px-6 sticky top-0 z-30">
      <div>
        <h1 className="text-base font-semibold text-text-primary">{page.title}</h1>
        <p className="text-xs text-text-muted">{page.subtitle}</p>
      </div>

      <div className="flex items-center gap-3">
        {/* Demo mode badge */}
        <div className={clsx(
          'flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border',
          isDemoMode
            ? 'bg-warning-subtle text-warning border-warning/20'
            : 'bg-success-subtle text-success border-success/20'
        )}>
          <Cpu className="w-3 h-3" />
          {isDemoMode ? 'Demo Mode' : `Live — ${agentStatus?.active_provider}`}
        </div>

        {/* Refresh indicator */}
        <button className="btn-ghost p-2 rounded" title="Data auto-refreshes every 10s">
          <RefreshCw className="w-4 h-4" />
        </button>

        {/* Notifications */}
        <button className="btn-ghost p-2 rounded relative">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-danger rounded-full" />
        </button>

        {/* User avatar */}
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent to-info flex items-center justify-center text-white text-xs font-bold">
          OP
        </div>
      </div>
    </header>
  )
}
