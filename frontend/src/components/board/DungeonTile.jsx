import { motion } from 'framer-motion';
import {
  Wind,
  Skull,
  Sparkles,
  Crown,
  DoorOpen,
  Navigation,
  Flame,
  CircleDot,
} from 'lucide-react';

const FACING_ROTATION = {
  NORTH: 0,
  EAST: 90,
  SOUTH: 180,
  WEST: 270,
};

export default function DungeonTile({
  x,
  y,
  gridSize,
  isCurrent,
  isVisited,
  isAdjacentToCurrent,
  facing,
  percepts,
  hasGold,
  wumpusKilled,
  actualMap,
  showFogOfWar,
  showTorchlight,
}) {
  const isExit = x === 0 && y === 0;
  const revealed = !showFogOfWar || isVisited || Boolean(actualMap);

  const isPit = actualMap?.pits?.some(([px, py]) => px === x && py === y);
  const isWumpus =
    actualMap?.wumpus_pos &&
    actualMap.wumpus_pos[0] === x &&
    actualMap.wumpus_pos[1] === y;
  const isGoldTile =
    actualMap?.gold_pos &&
    actualMap.gold_pos[0] === x &&
    actualMap.gold_pos[1] === y &&
    !hasGold;

  const tilePadding =
    gridSize === 8 ? 'p-1.5' : gridSize === 6 ? 'p-2' : 'p-2.5';

  return (
    <div
      className={`relative aspect-square overflow-hidden rounded-xl border transition-all duration-300 ${tilePadding} ${
        isCurrent
          ? 'border-dungeon-gold bg-dungeon-navy shadow-torch'
          : isVisited
          ? 'border-dungeon-stone bg-dungeon-navy/85'
          : revealed
          ? 'border-dungeon-stone/70 bg-dungeon-charcoal/90'
          : 'border-dungeon-stone/40 bg-[#090B0F]'
      }`}
      data-testid={`tile-${x}-${y}`}
    >
      {/* Torchlight radial glow on current and adjacent tiles */}
      {showTorchlight && (isCurrent || isAdjacentToCurrent) && (
        <div
          className={`pointer-events-none absolute inset-0 ${
            isCurrent
              ? 'bg-[radial-gradient(circle_at_center,rgba(212,175,55,0.22)_0%,transparent_72%)]'
              : 'bg-[radial-gradient(circle_at_center,rgba(212,175,55,0.08)_0%,transparent_75%)]'
          }`}
        />
      )}

      {/* Fog of war shroud for unexplored cells */}
      {!revealed && (
        <div className="pointer-events-none absolute inset-0 flex items-center justify-center bg-[#07090D]/90 backdrop-blur-[1px]">
          <span className="text-[10px] font-mono text-slate-600/70">
            {x},{y}
          </span>
        </div>
      )}

      {/* Coordinate label */}
      {revealed && (
        <span className="absolute left-1.5 top-1 text-[10px] font-mono text-slate-500">
          {x},{y}
        </span>
      )}

      {/* Exit portal marker */}
      {revealed && isExit && (
        <span
          title="Dungeon Entrance / Exit"
          className="absolute right-1.5 top-1 flex items-center gap-0.5 rounded bg-dungeon-emerald/15 px-1 py-0.5 text-[9px] font-semibold text-dungeon-emerald"
        >
          <DoorOpen className="h-2.5 w-2.5" />
          {gridSize <= 6 && 'EXIT'}
        </span>
      )}

      {/* Revealed Hazards & Gold (when game ends or fog disabled) */}
      {actualMap && isPit && (
        <motion.div
          initial={{ scale: 0.6, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className="absolute inset-0 flex flex-col items-center justify-center bg-black/55"
        >
          <CircleDot className="h-7 w-7 text-slate-400" />
          <span className="mt-0.5 text-[9px] font-bold uppercase tracking-wider text-slate-300">
            Pit
          </span>
        </motion.div>
      )}

      {actualMap && isWumpus && (
        <motion.div
          initial={{ scale: 0.6, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className={`absolute inset-0 flex flex-col items-center justify-center ${
            wumpusKilled ? 'bg-slate-900/60 opacity-60' : 'bg-dungeon-danger/20'
          }`}
        >
          <Skull
            className={`h-7 w-7 ${
              wumpusKilled ? 'text-slate-400' : 'text-dungeon-danger'
            }`}
          />
          <span
            className={`mt-0.5 text-[9px] font-bold uppercase tracking-wider ${
              wumpusKilled ? 'text-slate-400 line-through' : 'text-dungeon-danger'
            }`}
          >
            Wumpus
          </span>
        </motion.div>
      )}

      {actualMap && isGoldTile && (
        <motion.div
          initial={{ scale: 0.7, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className="absolute inset-0 flex flex-col items-center justify-center bg-dungeon-gold/15"
        >
          <Crown className="h-6 w-6 text-dungeon-gold" />
          <span className="mt-0.5 text-[9px] font-bold uppercase text-dungeon-gold">
            Gold
          </span>
        </motion.div>
      )}

      {/* Environmental Percept Badges on visited tiles */}
      {isVisited && percepts && (
        <div className="absolute bottom-1 left-1 right-1 flex flex-wrap items-center justify-center gap-1">
          {percepts.breeze && (
            <span
              title="Breeze (Pit nearby)"
              className="flex items-center gap-0.5 rounded bg-sky-500/20 px-1 py-0.5 text-[9px] text-sky-300"
            >
              <Wind className="h-2.5 w-2.5" />
            </span>
          )}
          {percepts.stench && (
            <span
              title="Stench (Wumpus nearby)"
              className="flex items-center gap-0.5 rounded bg-dungeon-danger/20 px-1 py-0.5 text-[9px] text-red-300"
            >
              <Skull className="h-2.5 w-2.5" />
            </span>
          )}
          {percepts.glitter && (
            <span
              title="Glitter (Gold here!)"
              className="flex items-center gap-0.5 rounded bg-dungeon-gold/25 px-1 py-0.5 text-[9px] text-dungeon-gold"
            >
              <Sparkles className="h-2.5 w-2.5" />
            </span>
          )}
        </div>
      )}

      {/* Explorer Character */}
      {isCurrent && (
        <motion.div
          layoutId="explorer-token"
          transition={{ type: 'spring', stiffness: 360, damping: 28 }}
          className="relative z-10 flex h-full w-full items-center justify-center"
        >
          <div className="flex flex-col items-center">
            <motion.div
              animate={{ rotate: FACING_ROTATION[facing] ?? 90 }}
              transition={{ duration: 0.18 }}
              className="flex h-9 w-9 items-center justify-center rounded-full border-2 border-dungeon-gold bg-dungeon-charcoal shadow-torch"
            >
              <Navigation className="h-4 w-4 fill-dungeon-gold text-dungeon-gold" />
            </motion.div>
            {showTorchlight && (
              <Flame className=" -mt-1.5 h-3 w-3 animate-pulse text-amber-400" />
            )}
          </div>
        </motion.div>
      )}
    </div>
  );
}
