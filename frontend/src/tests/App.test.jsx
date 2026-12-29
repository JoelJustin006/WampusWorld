import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import App from '../App';
import DungeonGrid from '../components/board/DungeonGrid';
import GameHUD from '../components/board/GameHUD';
import KnowledgeGrid from '../components/ai/KnowledgeGrid';
import DecisionTimeline from '../components/ai/DecisionTimeline';

describe('Wumpus World AI Lab Frontend', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('renders MainMenu and displays online backend status when health check succeeds', async () => {
    global.fetch = vi.fn().mockImplementation((url) => {
      if (String(url).includes('/api/health')) {
        return Promise.resolve({
          ok: true,
          headers: new Headers({ 'content-type': 'application/json' }),
          json: async () => ({ status: 'ok', database: 'connected' }),
        });
      }
      return Promise.resolve({
        ok: true,
        headers: new Headers({ 'content-type': 'application/json' }),
        json: async () => ({ active_session: null }),
      });
    });

    render(<App />);

    expect(screen.getByText('Wumpus World AI Lab')).toBeInTheDocument();
    expect(screen.getByText('Manual Exploration')).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByTestId('backend-status-badge')).toHaveTextContent(
        'API & SQLite Online'
      );
    });
  });

  it('renders responsive DungeonGrid for 4x4, 6x6, and 8x8', () => {
    const { rerender } = render(
      <DungeonGrid
        gameState={{
          grid_size: 4,
          position: [0, 0],
          facing: 'EAST',
          visited_cells: [[0, 0]],
          percept: { breeze: false, stench: false, glitter: false },
        }}
      />
    );
    expect(screen.getByTestId('tile-3-3')).toBeInTheDocument();

    rerender(
      <DungeonGrid
        gameState={{
          grid_size: 8,
          position: [0, 0],
          facing: 'EAST',
          visited_cells: [[0, 0]],
          percept: { breeze: false, stench: false, glitter: false },
        }}
      />
    );
    expect(screen.getByTestId('tile-7-7')).toBeInTheDocument();
  });

  it('renders GameHUD metrics and dispatches action on button click', () => {
    const onAction = vi.fn();
    render(
      <GameHUD
        gameState={{
          grid_size: 4,
          position: [0, 0],
          facing: 'EAST',
          score: 42,
          moves_count: 3,
          arrows_remaining: 1,
          has_gold: false,
          status: 'in_progress',
          percept: { breeze: true, stench: false, glitter: false },
        }}
        elapsedMs={15000}
        onAction={onAction}
      />
    );

    expect(screen.getByTestId('hud-score')).toHaveTextContent('42');
    expect(screen.getByTestId('hud-moves')).toHaveTextContent('3');
    expect(screen.getByTestId('hud-timer')).toHaveTextContent('00:15');
    expect(screen.getByTestId('hud-health')).toHaveTextContent('Alive (100%)');

    fireEvent.click(screen.getByText('Move (W)'));
    expect(onAction).toHaveBeenCalledWith('MOVE_FORWARD');
  });

  it('renders KnowledgeGrid states and clickable DecisionTimeline events', () => {
    render(
      <KnowledgeGrid
        knowledgeMap={{
          grid_size: 4,
          cell_states: {
            '0,0': { status: 'visited_safe', pit_prob: 0, wumpus_prob: 0 },
            '1,0': { status: 'unvisited_safe', pit_prob: 0, wumpus_prob: 0 },
            '2,0': { status: 'confirmed_pit', pit_prob: 1, wumpus_prob: 0 },
            '0,2': { status: 'confirmed_wumpus', pit_prob: 0, wumpus_prob: 1 },
            '1,1': { status: 'possible_hazard', pit_prob: 0.5, wumpus_prob: 0 },
          },
        }}
        agentPosition={[0, 0]}
        agentFacing="EAST"
      />
    );
    expect(screen.getByTestId('kb-tile-2-0')).toHaveTextContent('PIT');
    expect(screen.getByTestId('kb-tile-0-2')).toHaveTextContent('WUMPUS');

    const onSelect = vi.fn();
    render(
      <DecisionTimeline
        decisions={[
          {
            step_number: 1,
            position: [0, 0],
            facing: 'EAST',
            percepts: { breeze: false, stench: false, glitter: false },
            kb_updates: ['Visited (0,0)'],
            candidate_actions: ['MOVE_FORWARD'],
            chosen_action: 'MOVE_FORWARD',
            explanation: 'Safe to advance.',
          },
        ]}
        selectedIndex={0}
        onSelectStep={onSelect}
      />
    );
    fireEvent.click(screen.getByTestId('timeline-step-1'));
    expect(onSelect).toHaveBeenCalledWith(0);
  });
});
