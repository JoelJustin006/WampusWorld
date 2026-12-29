import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  History,
  Play,
  Pause,
  SkipBack,
  SkipForward,
  Trash2,
  Eye,
  CheckCircle2,
  XCircle,
} from 'lucide-react';
import {
  deleteHistorySession,
  getSessionReplay,
  listHistory,
} from '../services/api';
import DungeonGrid from '../components/board/DungeonGrid';
import DecisionTimeline from '../components/ai/DecisionTimeline';

export default function HistoryReplayPage() {
  const [sessions, setSessions] = useState([]);
  const [modeFilter, setModeFilter] = useState('all');
  const [replay, setReplay] = useState(null);
  const [stepIdx, setStepIdx] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  const fetchSessions = useCallback(async () => {
    setLoading(true);
    setErrorMsg('');
    try {
      const res = await listHistory({ mode: modeFilter, limit: 50 });
      setSessions(res.sessions || []);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoading(false);
    }
  }, [modeFilter]);

  useEffect(() => {
    fetchSessions();
  }, [fetchSessions]);

  useEffect(() => {
    if (!isPlaying || !replay?.steps?.length) return undefined;
    const timer = setInterval(() => {
      setStepIdx((prev) => {
        if (prev >= replay.steps.length - 1) {
          setIsPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, 450);
    return () => clearInterval(timer);
  }, [isPlaying, replay]);

  async function handleInspect(sessionId) {
    setIsPlaying(false);
    setErrorMsg('');
    try {
      const data = await getSessionReplay(sessionId);
      setReplay(data);
      setStepIdx(0);
    } catch (err) {
      setErrorMsg(err.message);
    }
  }

  async function handleDelete(sessionId) {
    try {
      await deleteHistorySession(sessionId);
      if (replay?.session?.id === sessionId) {
        setReplay(null);
      }
      fetchSessions();
    } catch (err) {
      setErrorMsg(err.message);
    }
  }

  const currentStep = replay?.steps?.[stepIdx] || null;
  const replayState = useMemo(() => {
    if (!replay) return null;
    const slice = replay.steps.slice(0, stepIdx + 1);
    const visited = [[0, 0], ...slice.map((s) => s.position)];
    return {
      grid_size: replay.session.grid_size,
      position: currentStep ? currentStep.position : [0, 0],
      facing: currentStep ? currentStep.facing : 'EAST',
      visited_cells: visited,
      percept: currentStep
        ? currentStep.percepts
        : { breeze: false, stench: false, glitter: false },
      has_gold:
        replay.session.gold_collected &&
        slice.some((s) => s.chosen_action === 'GRAB'),
      wumpus_killed:
        replay.session.wumpus_killed &&
        slice.some((s) => s.percepts?.scream),
    };
  }, [replay, stepIdx, currentStep]);

  return (
    <div className="space-y-6">
      <div className="dungeon-panel flex flex-wrap items-center justify-between gap-4 rounded-2xl p-6">
        <div className="flex items-center gap-3">
          <History className="h-7 w-7 text-amber-400" />
          <div>
            <h1 className="text-2xl font-bold text-white">
              Game History & Replay
            </h1>
            <p className="text-xs text-slate-400">
              Browse saved expeditions from SQLite and replay decisions step by step.
            </p>
          </div>
        </div>

        <select
          value={modeFilter}
          onChange={(e) => setModeFilter(e.target.value)}
          className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
        >
          <option value="all">All Modes</option>
          <option value="manual">Manual</option>
          <option value="autonomous">Autonomous AI</option>
          <option value="algorithm_lab">Algorithm Lab</option>
          <option value="experiment">Experiment</option>
        </select>
      </div>

      {errorMsg && (
        <div className="rounded-xl border border-dungeon-danger/50 bg-dungeon-danger/10 p-3 text-sm text-red-300">
          {errorMsg}
        </div>
      )}

      {/* Sessions Table */}
      <div className="dungeon-panel rounded-2xl p-5">
        {loading ? (
          <p className="text-xs text-slate-400">Loading sessions...</p>
        ) : sessions.length === 0 ? (
          <p className="text-xs text-slate-400">
            No saved sessions found. Play a manual game, run Autonomous AI, or run an experiment.
          </p>
        ) : (
          <div className="max-h-72 overflow-y-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-dungeon-stone text-slate-400">
                  <th className="py-2">Mode</th>
                  <th className="py-2">Algorithm</th>
                  <th className="py-2">Grid</th>
                  <th className="py-2">Outcome</th>
                  <th className="py-2">Score</th>
                  <th className="py-2">Moves</th>
                  <th className="py-2 text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {sessions.map((s) => (
                  <tr
                    key={s.id}
                    className={`border-b border-dungeon-stone/40 ${
                      replay?.session?.id === s.id
                        ? 'bg-dungeon-gold/10 text-white'
                        : 'text-slate-300'
                    }`}
                  >
                    <td className="py-2 capitalize">{s.mode}</td>
                    <td className="py-2 font-mono">{s.algorithm}</td>
                    <td className="py-2">
                      {s.grid_size}×{s.grid_size} ({s.difficulty})
                    </td>
                    <td className="py-2">
                      {s.status === 'won' ? (
                        <span className="inline-flex items-center gap-1 text-dungeon-emerald">
                          <CheckCircle2 className="h-3.5 w-3.5" /> Won
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-dungeon-danger">
                          <XCircle className="h-3.5 w-3.5" />{' '}
                          {s.outcome_reason || s.status}
                        </span>
                      )}
                    </td>
                    <td className="py-2 font-mono text-dungeon-gold">{s.score}</td>
                    <td className="py-2 font-mono">{s.moves_count}</td>
                    <td className="py-2 text-right">
                      <button
                        type="button"
                        onClick={() => handleInspect(s.id)}
                        className="mr-2 inline-flex items-center gap-1 rounded-lg border border-dungeon-gold/40 bg-dungeon-gold/10 px-2.5 py-1 text-[11px] font-medium text-dungeon-gold hover:bg-dungeon-gold/20"
                      >
                        <Eye className="h-3 w-3" /> Replay
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDelete(s.id)}
                        className="inline-flex items-center rounded-lg border border-dungeon-stone p-1 text-slate-400 hover:border-dungeon-danger hover:text-dungeon-danger"
                        title="Delete Session"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Interactive Replay Viewer */}
      {replay && (
        <div className="grid gap-6 lg:grid-cols-[1.1fr_1fr]">
          <div className="dungeon-panel space-y-4 rounded-2xl p-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-bold text-white">
                  Replay: {replay.session.algorithm} ({replay.session.grid_size}×
                  {replay.session.grid_size})
                </h2>
                <p className="text-xs text-slate-400">
                  Step {replay.steps.length ? stepIdx + 1 : 0} of{' '}
                  {replay.steps.length} • Final Score: {replay.session.score}
                </p>
              </div>
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setStepIdx((i) => Math.max(0, i - 1))}
                  className="rounded-lg border border-dungeon-stone bg-dungeon-charcoal p-2 text-slate-300 hover:text-white"
                >
                  <SkipBack className="h-4 w-4" />
                </button>
                <button
                  type="button"
                  onClick={() => setIsPlaying((p) => !p)}
                  className="rounded-lg bg-dungeon-gold p-2 text-dungeon-charcoal"
                >
                  {isPlaying ? (
                    <Pause className="h-4 w-4" />
                  ) : (
                    <Play className="h-4 w-4" />
                  )}
                </button>
                <button
                  type="button"
                  onClick={() =>
                    setStepIdx((i) =>
                      Math.min((replay.steps.length || 1) - 1, i + 1)
                    )
                  }
                  className="rounded-lg border border-dungeon-stone bg-dungeon-charcoal p-2 text-slate-300 hover:text-white"
                >
                  <SkipForward className="h-4 w-4" />
                </button>
              </div>
            </div>

            {replayState && (
              <DungeonGrid
                gameState={replayState}
                actualMap={replay.actual_map}
                showFogOfWar={false}
                showTorchlight={true}
              />
            )}
          </div>

          <DecisionTimeline
            decisions={replay.steps}
            selectedIndex={stepIdx}
            onSelectStep={(idx) => {
              setIsPlaying(false);
              setStepIdx(idx);
            }}
          />
        </div>
      )}
    </div>
  );
}
