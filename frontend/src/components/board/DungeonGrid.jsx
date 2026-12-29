import DungeonTile from './DungeonTile';

export default function DungeonGrid({
  gameState,
  cellPercepts = {},
  actualMap = null,
  showFogOfWar = true,
  showTorchlight = true,
}) {
  const gridSize = gameState?.grid_size || 4;
  const [curX, curY] = gameState?.position || [0, 0];
  const visitedSet = new Set(
    (gameState?.visited_cells || []).map(([vx, vy]) => `${vx},${vy}`)
  );

  // Render rows top-to-bottom (y = gridSize - 1 down to 0) so (0,0) is bottom-left.
  const rows = [];
  for (let y = gridSize - 1; y >= 0; y -= 1) {
    for (let x = 0; x < gridSize; x += 1) {
      const key = `${x},${y}`;
      const isCurrent = x === curX && y === curY;
      const isAdjacentToCurrent =
        Math.abs(x - curX) + Math.abs(y - curY) === 1;

      rows.push(
        <DungeonTile
          key={key}
          x={x}
          y={y}
          gridSize={gridSize}
          isCurrent={isCurrent}
          isVisited={visitedSet.has(key)}
          isAdjacentToCurrent={isAdjacentToCurrent}
          facing={gameState?.facing || 'EAST'}
          percepts={cellPercepts[key] || (isCurrent ? gameState?.percept : null)}
          hasGold={Boolean(gameState?.has_gold)}
          wumpusKilled={Boolean(gameState?.wumpus_killed)}
          actualMap={actualMap}
          showFogOfWar={showFogOfWar}
          showTorchlight={showTorchlight}
        />
      );
    }
  }

  const gridColsClass =
    gridSize === 8
      ? 'grid-cols-8 gap-1.5 max-w-[640px]'
      : gridSize === 6
      ? 'grid-cols-6 gap-2 max-w-[560px]'
      : 'grid-cols-4 gap-2.5 max-w-[460px]';

  return (
    <div className="dungeon-panel flex flex-col items-center justify-center rounded-2xl p-4 sm:p-6">
      <div className={`grid w-full ${gridColsClass}`}>{rows}</div>
    </div>
  );
}
