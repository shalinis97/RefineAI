import { useState } from 'react'
import { AgentCard, AGENT_CONFIGS } from '@/components/agents/AgentCard'
import { AgentChat } from '@/components/agents/AgentChat'
import { useAgentChat } from '@/hooks/useAgents'
import type { AgentType } from '@/types'
import { Trash2 } from 'lucide-react'

export function Agents() {
  const [selectedAgent, setSelectedAgent] = useState<AgentType>('supervisor')
  const { messages, isLoading, sendMessage, orchestrate, clearMessages } = useAgentChat(selectedAgent)

  const currentAgentConfig = AGENT_CONFIGS.find((a) => a.id === selectedAgent) ?? AGENT_CONFIGS[0]
  const isSuper = selectedAgent === 'supervisor'

  const handleAgentSelect = (id: AgentType) => {
    if (id !== selectedAgent) {
      setSelectedAgent(id)
      clearMessages()
    }
  }

  return (
    <div className="flex gap-5 h-[calc(100vh-112px)]">
      {/* Left: Agent Selection */}
      <div className="w-72 flex-shrink-0 flex flex-col gap-3 overflow-y-auto">
        <div className="section-title mb-1">Select Agent</div>

        {AGENT_CONFIGS.map((agent) => (
          <AgentCard
            key={agent.id}
            agent={agent}
            isSelected={selectedAgent === agent.id}
            onClick={() => handleAgentSelect(agent.id)}
          />
        ))}
      </div>

      {/* Right: Chat */}
      <div className="flex-1 flex flex-col gap-3 min-w-0">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-text-primary">{currentAgentConfig.name}</h2>
            <p className="text-xs text-text-muted">{currentAgentConfig.tagline}</p>
          </div>
          {messages.length > 0 && (
            <button
              onClick={clearMessages}
              className="btn-ghost text-xs flex items-center gap-1.5"
            >
              <Trash2 className="w-3.5 h-3.5" />
              Clear
            </button>
          )}
        </div>

        <div className="flex-1 min-h-0">
          <AgentChat
            messages={messages}
            isLoading={isLoading}
            onSend={isSuper ? orchestrate : sendMessage}
            agentName={currentAgentConfig.name}
            exampleQueries={currentAgentConfig.exampleQueries}
          />
        </div>
      </div>
    </div>
  )
}
