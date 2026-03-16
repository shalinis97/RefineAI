import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Printer, ChevronDown, ChevronRight, FileText } from 'lucide-react'
import { clsx } from 'clsx'
import type { Report } from '@/types'

function MarkdownContent({ content }: { content: string }) {
  return (
    <div className="prose prose-invert prose-sm max-w-none
      prose-headings:text-text-primary prose-headings:font-semibold
      prose-h1:text-xl prose-h1:border-b prose-h1:border-border prose-h1:pb-3 prose-h1:mb-6
      prose-h2:text-base prose-h2:text-accent-light prose-h2:mt-8
      prose-h3:text-sm prose-h3:text-text-secondary prose-h3:mt-6
      prose-p:text-text-secondary prose-p:leading-relaxed prose-p:text-sm
      prose-strong:text-text-primary prose-strong:font-semibold
      prose-code:text-info prose-code:bg-surface-3 prose-code:px-1 prose-code:py-0.5 prose-code:rounded prose-code:text-xs
      prose-pre:bg-surface-3 prose-pre:border prose-pre:border-border prose-pre:rounded-lg
      prose-table:text-xs prose-table:border-collapse
      prose-td:border prose-td:border-border prose-td:px-3 prose-td:py-2 prose-td:text-text-secondary
      prose-th:border prose-th:border-border prose-th:px-3 prose-th:py-2 prose-th:text-text-primary prose-th:bg-surface-3
      prose-li:text-text-secondary prose-li:text-sm
      prose-blockquote:border-l-accent prose-blockquote:text-text-muted
      prose-hr:border-border
    ">
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
    </div>
  )
}

interface Props {
  report?: Report
  isLoading?: boolean
}

export function ReportViewer({ report, isLoading }: Props) {
  const handlePrint = () => window.print()

  if (isLoading) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-8 bg-surface-3 rounded w-1/2" />
        {Array(8).fill(0).map((_, i) => (
          <div key={i} className="h-4 bg-surface-3 rounded" style={{ width: `${60 + Math.random() * 40}%` }} />
        ))}
      </div>
    )
  }

  if (!report) return null

  return (
    <div>
      {/* Report Header */}
      <div className="flex items-start justify-between mb-6 pb-4 border-b border-border">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-accent-subtle border border-accent/20 flex items-center justify-center">
            <FileText className="w-5 h-5 text-accent" />
          </div>
          <div>
            <h2 className="text-base font-bold text-text-primary">{report.title}</h2>
            <p className="text-xs text-text-muted">
              Generated {new Date(report.generated_at).toLocaleString()}
            </p>
          </div>
        </div>
        <button
          onClick={handlePrint}
          className="flex items-center gap-2 btn-ghost text-sm"
        >
          <Printer className="w-4 h-4" />
          Print / PDF
        </button>
      </div>

      {/* Report Content */}
      <div className="print:text-black">
        {report.sections.map((section, i) => (
          <MarkdownContent key={i} content={section.content} />
        ))}
      </div>
    </div>
  )
}
