import { useRef, useEffect, useState, KeyboardEvent } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Send, Bot, User, Clock, TrendingUp, AlertTriangle, CheckCircle, Info, Loader2 } from 'lucide-react'
import { clsx } from 'clsx'
import type { ChatMessage, AgentResponse, AgentRecommendation } from '@/types'

const PRIORITY_CONFIG = {
  immediate: { color: 'text-danger border-danger/20 bg-danger-subtle', icon: AlertTriangle },
  high: { color: 'text-warning border-warning/20 bg-warning-subtle', icon: AlertTriangle },
  medium: { color: 'text-accent border-accent/20 bg-accent-subtle', icon: Info },
  low: { color: 'text-text-muted border-border bg-surface-3', icon: CheckCircle },
}

function RecommendationItem({ rec }: { rec: AgentRecommendation }) {
  const config = PRIORITY_CONFIG[rec.priority]
  const Icon = config.icon
  return (
    <div className={clsx('p-2.5 rounded border flex gap-2.5', config.color)}>
      <Icon className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" />
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1 flex-wrap">
          <span className={clsx('text-[10px] font-bold uppercase px-1.5 py-0.5 rounded', config.color)}>
            {rec.priority}
          </span>
          {rec.timeline && (
            <span className="text-[10px] text-text-muted flex items-center gap-0.5">
              <Clock className="w-2.5 h-2.5" /> {rec.timeline}
            </span>
          )}
        </div>
        <p className="text-xs text-current break-words">{rec.action}</p>
        {rec.estimated_impact && (
          <p className="text-[11px] text-text-muted mt-1 flex items-center gap-1 break-words">
            <TrendingUp className="w-2.5 h-2.5 flex-shrink-0" /> {rec.estimated_impact}
          </p>
        )}
      </div>
    </div>
  )
}

function ConfidenceBar({ score }: { score: number }) {
  const pct = Math.round(score * 100)
  const color = pct >= 90 ? 'bg-success' : pct >= 75 ? 'bg-warning' : 'bg-danger'
  return (
    <div className="flex items-center gap-2 min-w-0">
      <span className="text-[11px] text-text-muted whitespace-nowrap">Confidence</span>
      <div className="flex-1 h-1.5 bg-surface-3 rounded-full overflow-hidden">
        <div className={clsx('h-full rounded-full transition-all duration-500', color)} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-[11px] font-medium text-text-secondary">{pct}%</span>
    </div>
  )
}

function AssistantBubble({ msg }: { msg: ChatMessage }) {
  const resp = msg.response
  return (
    <div className="flex gap-3 animate-slide-up">
      <div className="w-7 h-7 rounded-full bg-gradient-to-br from-accent to-info flex items-center justify-center flex-shrink-0 mt-1">
        <Bot className="w-3.5 h-3.5 text-white" />
      </div>
      <div className="flex-1 min-w-0 overflow-hidden">
        {msg.agent && (
          <div className="text-[11px] text-accent mb-1.5 font-medium">{msg.agent}</div>
        )}

        <div className="bg-surface-2 rounded-lg border border-border p-3.5">
          <div className="prose prose-invert prose-sm max-w-none text-text-secondary text-xs leading-relaxed">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
          </div>
        </div>

        {resp && (
          <div className="mt-2 space-y-2">
            <div className="flex items-center gap-3 flex-wrap">
              <ConfidenceBar score={resp.confidence_score} />
              <span className={clsx(
                'text-[10px] font-medium px-2 py-0.5 rounded-full border whitespace-nowrap',
                resp.decision_type === 'digital' ? 'text-accent border-accent/20 bg-accent-subtle' :
                resp.decision_type === 'physical' ? 'text-warning border-warning/20 bg-warning-subtle' :
                'text-info border-info/20 bg-info-subtle'
              )}>
                {resp.decision_type} decision
              </span>
              {resp.is_demo_mode && (
                <span className="text-[10px] text-text-muted px-1.5 py-0.5 rounded bg-surface-3 border border-border">
                  Demo Mode
                </span>
              )}
              <span className="text-[10px] text-text-muted">{resp.execution_time_ms}ms</span>
            </div>

            {resp.recommendations?.length > 0 && (
              <div>
                <div className="text-[11px] font-semibold text-text-secondary mb-1.5 uppercase tracking-wider">
                  Recommendations
                </div>
                <div className="space-y-1.5">
                  {resp.recommendations.map((rec, i) => (
                    <RecommendationItem key={i} rec={rec} />
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

function UserBubble({ msg }: { msg: ChatMessage }) {
  return (
    <div className="flex gap-3 justify-end animate-slide-up">
      <div className="bg-accent-subtle border border-accent/20 rounded-lg px-3.5 py-2.5 max-w-[80%]">
        <p className="text-xs text-text-primary break-words">{msg.content}</p>
      </div>
      <div className="w-7 h-7 rounded-full bg-surface-3 border border-border flex items-center justify-center flex-shrink-0 mt-0.5">
        <User className="w-3.5 h-3.5 text-text-muted" />
      </div>
    </div>
  )
}

function LoadingBubble({ agent }: { agent?: string }) {
  return (
    <div className="flex gap-3 animate-fade-in">
      <div className="w-7 h-7 rounded-full bg-gradient-to-br from-accent to-info flex items-center justify-center flex-shrink-0 mt-1">
        <Bot className="w-3.5 h-3.5 text-white" />
      </div>
      <div className="bg-surface-2 rounded-lg border border-border p-3.5">
        <div className="flex items-center gap-2 text-xs text-text-muted">
          <Loader2 className="w-3 h-3 animate-spin text-accent" />
          {agent ? `${agent} thinking...` : 'Analyzing...'}
        </div>
      </div>
    </div>
  )
}

function EmptyState({ agentName }: { agentName: string }) {
  return (
    <div className="flex flex-col items-center justify-center h-full py-10 text-center">
      <div className="w-12 h-12 rounded-full bg-accent-subtle border border-accent/20 flex items-center justify-center mb-3">
        <Bot className="w-6 h-6 text-accent" />
      </div>
      <div className="text-sm font-semibold text-text-primary mb-1">{agentName} Ready</div>
      <p className="text-xs text-text-muted max-w-xs">
        Click an example below or type your own question.
      </p>
    </div>
  )
}

interface Props {
  messages: ChatMessage[]
  isLoading: boolean
  onSend: (query: string) => void
  agentName: string
  exampleQueries: string[]
}

export function AgentChat({ messages, isLoading, onSend, agentName, exampleQueries }: Props) {
  const [input, setInput] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = () => {
    const trimmed = input.trim()
    if (!trimmed || isLoading) return
    onSend(trimmed)
    setInput('')
  }

  const handleKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="card flex flex-col h-full overflow-hidden">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden p-4 space-y-4 min-h-0">
        {messages.length === 0
          ? <EmptyState agentName={agentName} />
          : messages.map((msg) =>
              msg.isLoading ? (
                <LoadingBubble key={msg.id} agent={msg.agent} />
              ) : msg.role === 'user' ? (
                <UserBubble key={msg.id} msg={msg} />
              ) : (
                <AssistantBubble key={msg.id} msg={msg} />
              )
            )
        }
        <div ref={bottomRef} />
      </div>

      {/* Example queries — static, always visible above input */}
      <div className="border-t border-border px-3 pt-3">
        <div className="text-[10px] text-text-muted uppercase tracking-wider mb-1.5">Example queries</div>
        <div className="flex flex-wrap gap-1.5 mb-3">
          {exampleQueries.map((q, i) => (
            <button
              key={i}
              onClick={() => setInput(q)}
              className="text-[11px] text-text-muted bg-surface-2 border border-border rounded px-2.5 py-1 hover:border-accent/50 hover:text-accent-light hover:bg-accent-subtle transition-all duration-150 text-left"
            >
              {q}
            </button>
          ))}
        </div>

        {/* Input row */}
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKey}
            placeholder={`Ask ${agentName}...`}
            rows={2}
            disabled={isLoading}
            className="flex-1 input-dark resize-none text-xs leading-relaxed"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className={clsx(
              'px-3 py-2 rounded flex items-center justify-center transition-all',
              input.trim() && !isLoading
                ? 'btn-primary'
                : 'bg-surface-3 text-text-muted cursor-not-allowed'
            )}
          >
            {isLoading
              ? <Loader2 className="w-4 h-4 animate-spin" />
              : <Send className="w-4 h-4" />
            }
          </button>
        </div>
        <div className="text-[10px] text-text-muted mt-1.5 pb-2">
          Enter to send • Shift+Enter for new line
        </div>
      </div>
    </div>
  )
}
