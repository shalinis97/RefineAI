import { useState } from 'react'
import { Network, Send, Loader2, ArrowRight } from 'lucide-react'
import { clsx } from 'clsx'

interface Props {
  onOrchestrate: (query: string) => void
  isLoading: boolean
}

const QUICK_QUERIES = [
  "CDU-001 temperature is showing 412°C, what should we do?",
  "FCC MAB-001 blower at 7.8 mm/s vibration — is a shutdown needed?",
  "Are our NOx emissions currently within CPCB limits?",
  "What is the crude oil sulfur content in Tank TK-201?",
]

export function AgentOrchestrator({ onOrchestrate, isLoading }: Props) {
  const [query, setQuery] = useState('')

  const handleSend = (q?: string) => {
    const text = (q ?? query).trim()
    if (!text || isLoading) return
    onOrchestrate(text)
    if (!q) setQuery('')
  }

  return (
    <div className="card p-4">
      <div className="flex items-center gap-2 mb-3">
        <div className="w-8 h-8 rounded-lg bg-info-subtle border border-info/20 flex items-center justify-center">
          <Network className="w-4 h-4 text-info" />
        </div>
        <div>
          <div className="text-sm font-semibold text-text-primary">Orchestrate All Agents</div>
          <div className="text-[11px] text-text-muted">LangGraph supervisor auto-routes to best agent</div>
        </div>
      </div>

      {/* Quick queries */}
      <div className="grid grid-cols-2 gap-1.5 mb-3">
        {QUICK_QUERIES.map((q) => (
          <button
            key={q}
            onClick={() => handleSend(q)}
            disabled={isLoading}
            className="text-left text-[11px] text-text-muted bg-surface-2 hover:bg-surface-3 border border-border hover:border-info/30 rounded px-2.5 py-1.5 transition-colors flex items-center gap-1.5 group"
          >
            <ArrowRight className="w-2.5 h-2.5 text-info/50 group-hover:text-info flex-shrink-0" />
            <span className="line-clamp-1">{q}</span>
          </button>
        ))}
      </div>

      {/* Custom query */}
      <div className="flex gap-2">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Or ask anything — supervisor will route it..."
          className="flex-1 input-dark text-xs"
          disabled={isLoading}
        />
        <button
          onClick={() => handleSend()}
          disabled={!query.trim() || isLoading}
          className={clsx(
            'px-3 py-2 rounded flex items-center gap-1.5 text-xs font-medium transition-all',
            query.trim() && !isLoading
              ? 'bg-info text-white hover:bg-info/80'
              : 'bg-surface-3 text-text-muted cursor-not-allowed'
          )}
        >
          {isLoading ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Send className="w-3.5 h-3.5" />}
          Route
        </button>
      </div>
    </div>
  )
}
