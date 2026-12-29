import { X, Wind, Skull, Sparkles, Keyboard } from 'lucide-react';

export default function HowToPlayModal({ open, onClose }) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
      <div className="dungeon-panel w-full max-w-lg rounded-2xl border border-dungeon-gold/40 p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-dungeon-gold">
            How to Play Wumpus World
          </h2>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1 text-slate-400 hover:bg-dungeon-stone/50 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-4 space-y-3 text-sm text-slate-300">
          <p>
            Start at <strong className="text-white">(0,0)</strong> facing East.
            Find the hidden <strong className="text-dungeon-gold">Gold</strong>,
            grab it, and return to <strong className="text-dungeon-emerald">(0,0)</strong> to
            climb out alive.
          </p>

          <div className="space-y-2 rounded-xl border border-dungeon-stone bg-dungeon-charcoal/80 p-3 text-xs">
            <p className="flex items-center gap-2">
              <Wind className="h-4 w-4 text-sky-300" />
              <span><strong>Breeze:</strong> A bottomless Pit is in an adjacent cell.</span>
            </p>
            <p className="flex items-center gap-2">
              <Skull className="h-4 w-4 text-red-400" />
              <span><strong>Stench:</strong> The Wumpus is in an adjacent cell.</span>
            </p>
            <p className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-dungeon-gold" />
              <span><strong>Glitter:</strong> Gold is in your current cell — press G to Grab!</span>
            </p>
          </div>

          <div className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal/80 p-3 text-xs">
            <p className="mb-1.5 flex items-center gap-1.5 font-semibold text-white">
              <Keyboard className="h-4 w-4 text-dungeon-gold" /> Keyboard Controls
            </p>
            <p className="text-slate-400">
              <strong>W / ↑</strong> Move Forward • <strong>A / ←</strong> Turn Left •{' '}
              <strong>D / →</strong> Turn Right • <strong>G</strong> Grab Gold •{' '}
              <strong>F / Space</strong> Shoot Arrow • <strong>C</strong> Climb Exit
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
