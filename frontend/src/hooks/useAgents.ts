import { useState, useCallback } from 'react'
import { useQuery } from '@tanstack/react-query'
import { toast } from 'sonner'
import { queryAgent, orchestrateAgents, fetchAgentStatus } from '@/lib/api'
import type { AgentType, AgentResponse, OrchestrateResponse, ChatMessage } from '@/types'

export function useAgentStatus() {
  return useQuery({
    queryKey: ['agent-status'],
    queryFn: fetchAgentStatus,
    staleTime: 60_000,
  })
}

export function useAgentChat(selectedAgent: AgentType) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [isLoading, setIsLoading] = useState(false)

  const sendMessage = useCallback(async (query: string) => {
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: query,
      timestamp: new Date(),
    }

    const loadingMsg: ChatMessage = {
      id: `loading-${Date.now()}`,
      role: 'assistant',
      content: '',
      timestamp: new Date(),
      isLoading: true,
      agent: selectedAgent,
    }

    setMessages((prev) => [...prev, userMsg, loadingMsg])
    setIsLoading(true)

    try {
      const response: AgentResponse = await queryAgent(selectedAgent, query)
      const assistantMsg: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.analysis,
        agent: response.agent_name,
        response,
        timestamp: new Date(),
      }

      setMessages((prev) => prev.filter((m) => !m.isLoading).concat(assistantMsg))
    } catch (err) {
      toast.error('Agent query failed. Please try again.')
      setMessages((prev) => prev.filter((m) => !m.isLoading))
    } finally {
      setIsLoading(false)
    }
  }, [selectedAgent])

  const orchestrate = useCallback(async (query: string) => {
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: query,
      timestamp: new Date(),
    }

    const loadingMsg: ChatMessage = {
      id: `loading-${Date.now()}`,
      role: 'assistant',
      content: '',
      timestamp: new Date(),
      isLoading: true,
      agent: 'supervisor',
    }

    setMessages((prev) => [...prev, userMsg, loadingMsg])
    setIsLoading(true)

    try {
      const result: OrchestrateResponse = await orchestrateAgents(query)
      const assistantMsg: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: result.response.analysis,
        agent: result.response.agent_name,
        response: {
          ...result.response,
          analysis: `**Routed to: ${result.routed_to}**\n*${result.routing_reason}*\n\n${result.response.analysis}`,
        },
        timestamp: new Date(),
      }

      setMessages((prev) => prev.filter((m) => !m.isLoading).concat(assistantMsg))
    } catch (err) {
      toast.error('Orchestration failed. Please try again.')
      setMessages((prev) => prev.filter((m) => !m.isLoading))
    } finally {
      setIsLoading(false)
    }
  }, [])

  const clearMessages = useCallback(() => setMessages([]), [])

  return { messages, isLoading, sendMessage, orchestrate, clearMessages }
}
