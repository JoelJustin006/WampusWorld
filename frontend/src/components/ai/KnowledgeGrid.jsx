import { motion } from 'framer-motion';
import {
  ShieldCheck,
  Skull,
  CircleDot,
  AlertTriangle,
  HelpCircle,
  Crown,
  Navigation,
} from 'lucide-react';

const FACING_ROTATION = {
  NORTH: 0,
  EAST: 90,
  SOUTH: 180,
  WEST: 270,
};

const LEGEND = [
  { label: 'Visited Safe', cls: 'bg-dungeon-emerald/25 border-dungeon-emerald/60' },
  { label: 'Proven Safe', cls: 'bg-teal-500/15 border-teal-400/50 border-dashed' },
  { label: 'Known Pit', cls: 'bg-dungeon-danger/25 border-dungeon-danger/70' },
  { label: 'Known Wumpus', cls: 'bg-red-900/40 border-dungeon-danger' },
  { label: 'Possible Hazard', cls: 'bg-amber-500/20 border-amber-400/60' },
  { label: 'Unknown', cls: 'bg-dungeon-charcoal border-dungeon-stone/50' },
];

export default function KnowledgeGrid({
  knowledgeMap,
  agentPosition = [0, 0],
  agentFacing = 'EAST',
  hasGold = false,
}) {
  const gridSize = knowledgeMap?.grid_size || 4;
  const cellStates = knowledgeMap?.cell_states || {};
  const goldLoc = knowledgeMap?.gold_location;
  const [ax, ay] = agentPosition;

  const gridColsClass =
    gridSize === 8
      ? 'grid-cols-8 gap-1.5 max-w-[560px]'
      : gridSize === 6
      ? 'grid-cols-6 gap-2 max-w-[500px]'
      : 'grid-cols-4 gap-2.5 max-w-[420px]';

  const tiles = [];
  for (let y = gridSize - 1; y >= 0; y -= 1) {
    for (let x = 0; x < gridSize; x += 1) {
      const key = `${x},${y}`;
      const info = cellStates[key] || {
        status: 'unknown',
        pit_prob: 0.15,
        wumpus_prob: 0.05,
      };
      const isAgent = x === ax && y === ay;
      const isGold =
        goldLoc && goldLoc[0] === x && goldLoc[1] === y && !hasGold;

      let styleClass = 'border-dungeon-stone/50 bg-dungeon-charcoal text-slate-500';
      if (info.status === 'visited_safe') {
        styleClass =
          'border-dungeon-emerald/60 bg-dungeon-emerald/15 text-dungeon-emerald';
      } else if (info.status === 'unvisited_safe') {
        styleClass =
          'border-dashed border-teal-400/60 bg-teal-500/10 text-teal-300';
      } else if (info.status === 'confirmed_pit') {
        styleClass =
          'border-dungeon-danger/80 bg-dungeon-danger/25 text-red-300';
      } else if (info.status === 'confirmed_wumpus') {
        styleClass =
          'border-dungeon-danger bg-red-900/40 text-red-200';
      } else if (info.status === 'possible_hazard') {
        styleClass =
          'border-amber-400/60 bg-amber-500/15 text-amber-300';
      }

      const maxProb = Math.max(info.pit_prob || 0, info.wumpus_prob || 0);

      tiles.push(
        <div
          key={key}
          data-testid={`kb-tile-${x}-${y}`}
          className={`relative flex aspect-square flex-col items-center justify-center rounded-xl border p-1.5 transition-all ${styleClass} ${
            isAgent ? 'ring-2 ring-dungeon-gold shadow-torch' : ''
          }`}
        >
          <span className="absolute left-1.5 top-1 text-[9px] font-mono opacity-70">
            {x},{y}
          </span>

          {isAgent ? (
            <motion.div
              animate={{ rotate: FACING_ROTATION[agentFacing] ?? 90 }}
              transition={{ duration: 0.18 }}
              className="flex h-8 w-8 items-center justify-center rounded-full border-2 border-dungeon-gold bg-dungeon-charcoal"
            >
              <Navigation className="h-4 w-4 fill-dungeon-gold text-dungeon-gold" />
            </motion.div>
          ) : isGold ? (
            <div className="flex flex-col items-center text-dungeon-gold">
              <Crown className="h-5 w-5" />
              <span className="text-[9px] font-bold">GOLD</span>
            </div>
          ) : info.status === 'visited_safe' || info.status === 'unvisited_safe' ? (
            <div className="flex flex-col items-center">
              <ShieldCheck className="h-4 w-4" />
              {gridSize <= 6 && (
                <span className="mt-0.5 text-[9px] font-semibold">
                  {info.status === 'visited_safe' ? 'VISITED' : 'SAFE'}
                </span>
              )}
            </div>
          ) : info.status === 'confirmed_pit' ? (
            <div className="flex flex-col items-center">
              <CircleDot className="h-5 w-5" />
              <span className="text-[9px] font-bold">PIT</span>
            </div>
          ) : info.status === 'confirmed_wumpus' ? (
            <div className="flex flex-col items-center">
              <Skull className="h-5 w-5" />
              <span className="text-[9px] font-bold">WUMPUS</span>
            </div>
          ) : info.status === 'possible_hazard' ? (
            <div className="flex flex-col items-center">
              <AlertTriangle className="h-4 w-4" />
              <span className="mt-0.5 text-[9px] font-mono">
                {Math.round(maxProb * 100)}%
              </span>
            </div>
          ) : (
            <HelpCircle className="h-4 w-4 opacity-50" />
          )}
        </div>
      );
    }
  }

  return (
    <div className="dungeon-panel flex flex-col items-center rounded-2xl p-4 sm:p-5">
      <div className={`grid w-full ${gridColsClass}`}>{tiles}</div>
      <div className="mt-4 flex flex-wrap items-center justify-center gap-2 text-[11px]">
        {LEGEND.map((item) => (
          <span
            key={item.label}
            className="inline-flex items-center gap-1.5 text-slate-300"
          >
            <span className={`h-3 w-3 rounded border ${item.cls}`} />
            {item.label}
          </span>
        ))}
      </div>
    </div>
  );
}
