import {
  ArrowUp,
  RotateCcw,
  RotateCw,
  Hand,
  Crosshair,
  LogOut,
  Trophy,
  Footprints,
  Clock,
  HeartPulse,
  Crown,
  Wind,
  Skull,
  Sparkles,
  AlertTriangle,
  Volume2,
} from 'lucide-react';

function formatElapsed(ms) {
  const totalSeconds = Math.max(0, Math.floor(ms / 1000));
  const mins = String(Math.floor(totalSeconds / 60)).padStart(2, '0');
  const secs = String(totalSeconds % 60).padStart(2, '0');
  return `${mins}:${secs}`;
}

export default function GameHUD({
  gameState,
  elapsedMs,
  onAction,
  disabled = false,
  difficulty = 'normal',
}) {
  const status = gameState?.status || 'in_progress';
  const percept = gameState?.percept || {};
  const isAtExit =
    gameState?.position?.[0] === 0 && gameState?.position?.[1] === 0;

  const healthLabel =
    status === 'won'
      ? 'Escaped'
      : status === 'lost'
      ? 'Fallen'
      : 'Alive (100%)';

  return (
    <div className="space-y-4">
      {/* Top Status & Metrics */}
      <div className="dungeon-panel rounded-2xl p-4">
        <div className="mb-3 flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Explorer Telemetry
          </span>
          <span className="rounded-full border border-dungeon-stone bg-dungeon-charcoal px-2.5 py-0.5 text-[11px] font-medium capitalize text-slate-300">
            {gameState?.grid_size}×{gameState?.grid_size} • {difficulty}
          </span>
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          <div className="rounded-xl border border-dungeon-stone/70 bg-dungeon-charcoal/80 p-3">
            <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
              <HeartPulse className="h-3.5 w-3.5 text-dungeon-emerald" />
              <span>Health Status</span>
            </div>
            <p
              className={`mt-1 text-sm font-bold ${
                status === 'lost'
                  ? 'text-dungeon-danger'
                  : status === 'won'
                  ? 'text-dungeon-gold'
                  : 'text-dungeon-emerald'
              }`}
              data-testid="hud-health"
            >
              {healthLabel}
            </p>
          </div>

          <div className="rounded-xl border border-dungeon-stone/70 bg-dungeon-charcoal/80 p-3">
            <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
              <Trophy className="h-3.5 w-3.5 text-dungeon-gold" />
              <span>Score</span>
            </div>
            <p
              className="mt-1 text-sm font-bold text-dungeon-gold"
              data-testid="hud-score"
            >
              {gameState?.score ?? 0}
            </p>
          </div>

          <div className="rounded-xl border border-dungeon-stone/70 bg-dungeon-charcoal/80 p-3">
            <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
              <Footprints className="h-3.5 w-3.5 text-sky-400" />
              <span>Moves</span>
            </div>
            <p
              className="mt-1 text-sm font-bold text-white"
              data-testid="hud-moves"
            >
              {gameState?.moves_count ?? 0}
            </p>
          </div>

          <div className="rounded-xl border border-dungeon-stone/70 bg-dungeon-charcoal/80 p-3">
            <div className="flex items-center gap-1.5 text-[11px] text-slate-400">
              <Clock className="h-3.5 w-3.5 text-amber-400" />
              <span>Timer</span>
            </div>
            <p
              className="mt-1 font-mono text-sm font-bold text-white"
              data-testid="hud-timer"
            >
              {formatElapsed(elapsedMs)}
            </p>
          </div>
        </div>

        <div className="mt-3 flex items-center justify-between rounded-xl border border-dungeon-stone/70 bg-dungeon-charcoal/60 px-3 py-2 text-xs">
          <span className="flex items-center gap-1.5 text-slate-300">
            <Crosshair className="h-3.5 w-3.5 text-amber-400" />
            Arrows: <strong>{gameState?.arrows_remaining ?? 0}</strong>
          </span>
          <span
            className={`flex items-center gap-1.5 font-semibold ${
              gameState?.has_gold ? 'text-dungeon-gold' : 'text-slate-400'
            }`}
          >
            <Crown className="h-3.5 w-3.5" />
            {gameState?.has_gold ? 'Gold Secured' : 'No Gold'}
          </span>
        </div>
      </div>

      {/* Active Percepts */}
      <div className="dungeon-panel rounded-2xl p-4">
        <p className="mb-2.5 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Current Percepts
        </p>
        <div className="flex flex-wrap gap-2">
          <span
            className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-medium ${
              percept.breeze
                ? 'border-sky-400/50 bg-sky-500/15 text-sky-300'
                : 'border-dungeon-stone/50 bg-dungeon-charcoal/50 text-slate-500'
            }`}
          >
            <Wind className="h-3.5 w-3.5" /> Breeze
          </span>
          <span
            className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-medium ${
              percept.stench
                ? 'border-dungeon-danger/50 bg-dungeon-danger/15 text-red-300'
                : 'border-dungeon-stone/50 bg-dungeon-charcoal/50 text-slate-500'
            }`}
          >
            <Skull className="h-3.5 w-3.5" /> Stench
          </span>
          <span
            className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-medium ${
              percept.glitter
                ? 'border-dungeon-gold/60 bg-dungeon-gold/20 text-dungeon-gold'
                : 'border-dungeon-stone/50 bg-dungeon-charcoal/50 text-slate-500'
            }`}
          >
            <Sparkles className="h-3.5 w-3.5" /> Glitter
          </span>
          {percept.bump && (
            <span className="inline-flex items-center gap-1 rounded-lg border border-amber-400/50 bg-amber-500/15 px-2.5 py-1 text-xs font-medium text-amber-300">
              <AlertTriangle className="h-3.5 w-3.5" /> Bump
            </span>
          )}
          {percept.scream && (
            <span className="inline-flex items-center gap-1 rounded-lg border border-dungeon-emerald/50 bg-dungeon-emerald/15 px-2.5 py-1 text-xs font-medium text-dungeon-emerald">
              <Volume2 className="h-3.5 w-3.5" /> Scream!
            </span>
          )}
        </div>
      </div>

      {/* Tactile Controls */}
      <div className="dungeon-panel rounded-2xl p-4">
        <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Explorer Controls
        </p>
        <div className="grid grid-cols-3 gap-2">
          <button
            type="button"
            disabled={disabled}
            onClick={() => onAction('TURN_LEFT')}
            className="flex flex-col items-center justify-center gap-1 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2.5 text-xs font-medium text-slate-200 transition hover:border-dungeon-gold/50 hover:text-dungeon-gold disabled:opacity-40"
          >
            <RotateCcw className="h-4 w-4" />
            <span>Turn L (A)</span>
          </button>
          <button
            type="button"
            disabled={disabled}
            onClick={() => onAction('MOVE_FORWARD')}
            className="flex flex-col items-center justify-center gap-1 rounded-xl border border-dungeon-gold/50 bg-dungeon-gold/15 px-3 py-2.5 text-xs font-semibold text-dungeon-gold transition hover:bg-dungeon-gold/25 disabled:opacity-40"
          >
            <ArrowUp className="h-4 w-4" />
            <span>Move (W)</span>
          </button>
          <button
            type="button"
            disabled={disabled}
            onClick={() => onAction('TURN_RIGHT')}
            className="flex flex-col items-center justify-center gap-1 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2.5 text-xs font-medium text-slate-200 transition hover:border-dungeon-gold/50 hover:text-dungeon-gold disabled:opacity-40"
          >
            <RotateCw className="h-4 w-4" />
            <span>Turn R (D)</span>
          </button>

          <button
            type="button"
            disabled={disabled || !percept.glitter}
            onClick={() => onAction('GRAB')}
            className="flex flex-col items-center justify-center gap-1 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2.5 text-xs font-medium text-dungeon-gold transition hover:border-dungeon-gold disabled:opacity-40"
          >
            <Hand className="h-4 w-4" />
            <span>Grab (G)</span>
          </button>
          <button
            type="button"
            disabled={disabled || (gameState?.arrows_remaining ?? 0) <= 0}
            onClick={() => onAction('SHOOT')}
            className="flex flex-col items-center justify-center gap-1 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2.5 text-xs font-medium text-red-300 transition hover:border-dungeon-danger disabled:opacity-40"
          >
            <Crosshair className="h-4 w-4" />
            <span>Shoot (F)</span>
          </button>
          <button
            type="button"
            disabled={disabled || !isAtExit}
            onClick={() => onAction('CLIMB')}
            className="flex flex-col items-center justify-center gap-1 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2.5 text-xs font-medium text-dungeon-emerald transition hover:border-dungeon-emerald disabled:opacity-40"
          >
            <LogOut className="h-4 w-4" />
            <span>Climb (C)</span>
          </button>
        </div>
      </div>
    </div>
  );
}
