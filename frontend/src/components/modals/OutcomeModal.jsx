import { motion } from 'framer-motion';
import { Trophy, Skull, RotateCcw, SlidersHorizontal, Home } from 'lucide-react';

const OUTCOME_TEXT = {
  escaped_with_gold: {
    title: 'Victory! Gold Secured',
    subtitle: 'You navigated the dungeon, claimed the treasure, and escaped alive.',
  },
  escaped_without_gold: {
    title: 'Retreated Empty-Handed',
    subtitle: 'You climbed out of the cave without recovering the gold.',
  },
  pit_death: {
    title: 'Fallen into an Abyssal Pit',
    subtitle: 'The dungeon claimed another explorer in the dark.',
  },
  wumpus_death: {
    title: 'Devoured by the Wumpus',
    subtitle: 'You walked straight into the lair of the Wumpus.',
  },
  aborted: {
    title: 'Expedition Aborted',
    subtitle: 'The expedition was terminated early.',
  },
};

export default function OutcomeModal({
  gameState,
  elapsedMs,
  onPlayAgain,
  onChangeSetup,
  onMainMenu,
}) {
  if (!gameState || gameState.status === 'in_progress') return null;

  const isWin = gameState.status === 'won';
  const copy = OUTCOME_TEXT[gameState.outcome_reason] || {
    title: isWin ? 'Victory!' : 'Defeat',
    subtitle: 'Expedition concluded.',
  };
  const seconds = (elapsedMs / 1000).toFixed(1);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        className={`dungeon-panel w-full max-w-md rounded-2xl border p-6 text-center shadow-2xl ${
          isWin ? 'border-dungeon-gold/60' : 'border-dungeon-danger/60'
        }`}
      >
        <div
          className={`mx-auto flex h-14 w-14 items-center justify-center rounded-full border ${
            isWin
              ? 'border-dungeon-gold/50 bg-dungeon-gold/15 text-dungeon-gold'
              : 'border-dungeon-danger/50 bg-dungeon-danger/15 text-dungeon-danger'
          }`}
        >
          {isWin ? <Trophy className="h-7 w-7" /> : <Skull className="h-7 w-7" />}
        </div>

        <h2 className="mt-4 text-2xl font-bold text-white">{copy.title}</h2>
        <p className="mt-1.5 text-sm text-slate-300">{copy.subtitle}</p>

        <div className="mt-5 grid grid-cols-3 gap-2 rounded-xl border border-dungeon-stone bg-dungeon-charcoal/80 p-3 text-xs">
          <div>
            <p className="text-slate-400">Final Score</p>
            <p className="mt-0.5 text-base font-bold text-dungeon-gold">
              {gameState.score}
            </p>
          </div>
          <div>
            <p className="text-slate-400">Moves</p>
            <p className="mt-0.5 text-base font-bold text-white">
              {gameState.moves_count}
            </p>
          </div>
          <div>
            <p className="text-slate-400">Time</p>
            <p className="mt-0.5 text-base font-bold text-white">{seconds}s</p>
          </div>
        </div>

        <p className="mt-3 text-xs text-slate-400">
          The full dungeon map has been revealed behind this dialog.
        </p>

        <div className="mt-6 flex flex-col gap-2 sm:flex-row">
          <button
            type="button"
            onClick={onPlayAgain}
            className="flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-dungeon-gold px-4 py-2.5 text-sm font-semibold text-dungeon-charcoal transition hover:brightness-110"
          >
            <RotateCcw className="h-4 w-4" />
            Play Again
          </button>
          <button
            type="button"
            onClick={onChangeSetup}
            className="flex flex-1 items-center justify-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-4 py-2.5 text-sm font-medium text-slate-200 transition hover:border-dungeon-gold/50"
          >
            <SlidersHorizontal className="h-4 w-4" />
            Setup
          </button>
          <button
            type="button"
            onClick={onMainMenu}
            className="flex items-center justify-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-4 py-2.5 text-sm font-medium text-slate-300 transition hover:text-white"
          >
            <Home className="h-4 w-4" />
          </button>
        </div>
      </motion.div>
    </div>
  );
}
