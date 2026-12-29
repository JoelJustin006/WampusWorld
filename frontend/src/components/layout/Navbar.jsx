import { NavLink } from 'react-router-dom';
import {
  Flame,
  Compass,
  BrainCircuit,
  FlaskConical,
  BarChart3,
  History,
  Settings,
  Wifi,
  WifiOff,
} from 'lucide-react';

const NAV_ITEMS = [
  { to: '/', label: 'Menu', icon: Flame },
  { to: '/play', label: 'Manual Play', icon: Compass },
  { to: '/ai', label: 'Autonomous AI', icon: BrainCircuit },
  { to: '/lab', label: 'Algorithm Lab', icon: FlaskConical },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
  { to: '/history', label: 'History', icon: History },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function Navbar({ health }) {
  const isOnline = health?.status === 'ok';

  return (
    <header className="sticky top-0 z-40 border-b border-dungeon-stone bg-dungeon-charcoal/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3">
        <NavLink to="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-dungeon-gold/40 bg-dungeon-navy shadow-torch">
            <Flame className="h-5 w-5 text-dungeon-gold" />
          </div>
          <div>
            <p className="text-sm font-bold tracking-wider text-dungeon-gold">
              WUMPUS WORLD AI LAB
            </p>
            <p className="text-[11px] text-slate-400">
              BCS515B Intelligent Agent System
            </p>
          </div>
        </NavLink>

        <nav className="flex flex-wrap items-center gap-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                  isActive
                    ? 'border border-dungeon-gold/40 bg-dungeon-navy text-dungeon-gold'
                    : 'text-slate-300 hover:bg-dungeon-navy/70 hover:text-white'
                }`
              }
            >
              <Icon className="h-3.5 w-3.5" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div
          className={`flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium ${
            isOnline
              ? 'border-dungeon-emerald/40 bg-dungeon-emerald/10 text-dungeon-emerald'
              : 'border-dungeon-danger/40 bg-dungeon-danger/10 text-dungeon-danger'
          }`}
          data-testid="backend-status-badge"
        >
          {isOnline ? (
            <Wifi className="h-3.5 w-3.5" />
          ) : (
            <WifiOff className="h-3.5 w-3.5" />
          )}
          <span>{isOnline ? 'API & SQLite Online' : 'Backend Offline'}</span>
        </div>
      </div>
    </header>
  );
}
