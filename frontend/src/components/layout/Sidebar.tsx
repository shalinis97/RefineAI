import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, Bot, GitBranch, BarChart3,
  FileText, Flame, ChevronRight
} from 'lucide-react'
import { clsx } from 'clsx'

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, exact: true },
  { to: '/agents', label: 'AI Agents', icon: Bot },
  { to: '/workflows', label: 'Workflows', icon: GitBranch },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/reports', label: 'Reports', icon: FileText },
]

export function Sidebar() {
  return (
    <aside className="fixed left-0 top-0 h-screen w-60 bg-surface border-r border-border flex flex-col z-40">
      {/* Logo */}
      <div className="px-5 py-5 border-b border-border">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-gradient-to-br from-accent to-info rounded-lg flex items-center justify-center shadow-glow">
            <Flame className="w-4 h-4 text-white" />
          </div>
          <div>
            <div className="text-sm font-bold text-text-primary tracking-wide">RefineAI</div>
            <div className="text-[10px] text-text-muted font-medium uppercase tracking-wider">Refinery OS</div>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        <div className="section-title px-2 mb-3">Navigation</div>
        {navItems.map(({ to, label, icon: Icon, exact }) => (
          <NavLink
            key={to}
            to={to}
            end={exact}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded text-sm font-medium transition-all duration-150 group',
                isActive
                  ? 'bg-accent-subtle text-accent-light border border-accent/20'
                  : 'text-text-secondary hover:text-text-primary hover:bg-surface-2'
              )
            }
          >
            {({ isActive }) => (
              <>
                <Icon className={clsx('w-4 h-4 flex-shrink-0', isActive ? 'text-accent' : 'text-text-muted group-hover:text-text-secondary')} />
                <span className="flex-1">{label}</span>
                {isActive && <ChevronRight className="w-3 h-3 text-accent/60" />}
              </>
            )}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-5 py-4 border-t border-border">
        <div className="flex items-center gap-2 mb-2">
          <div className="w-2 h-2 rounded-full bg-success animate-pulse-slow" />
          <span className="text-xs text-text-muted">All systems operational</span>
        </div>
        <div className="text-[10px] text-text-muted">
          v1.0.0 • AI for Oil & Gas
        </div>
      </div>
    </aside>
  )
}
