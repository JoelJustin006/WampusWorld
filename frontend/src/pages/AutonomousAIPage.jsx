import { useCallback, useEffect, useState } from 'react';
import {
  BrainCircuit,
  Play,
  Pause,
  StepForward,
  RotateCcw,
  Eye,
  Lock,
  Gauge,
} from 'lucide-react';
import { createAISession, stepAISession } from '../services/api';
import { useSettings } from '../context/SettingsContext';
import KnowledgeGrid from '../components/ai/KnowledgeGrid';
import KBInspector from '../components/ai/KBInspector';
import DecisionTimeline from '../components/ai/DecisionTimeline';
import DungeonGrid from '../components/board/DungeonGrid';

export default function AutonomousAIPage() {
  const { settings } = useSettings();
  const [gridSize, setGridSize] = useState(settings.default_grid_size || 4);
  const [difficulty, setDifficulty] = useState(
    settings.default_difficulty || 'normal'
  );
  const [seedInput, setSeedInput] = useState('');
  const [speedMs, setSpeedMs] = useState(settings.simulation_speed_ms || 450);

  const [session, setSession] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [busy, setBusy] = useState(false);
  const [selectedStepIdx, setSelectedStepIdx] = useState(null);
  const [viewMode, setViewMode] = useState('knowledge'); // 'knowledge' | 'actual'
  const [errorMsg, setErrorMsg] = useState('');

  async function handleStartSession() {
    setIsPlaying(false);
    setBusy(true);
    setErrorMsg('');
    setViewMode('knowledge');
    setSelectedStepIdx(null);
    try {
      const data = await createAISession({
        grid_size: gridSize,
        difficulty,
        seed: seedInput !== '' ? Number(seedInput) : null,
      });
      setSession(data);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setBusy(false);
    }
  }

  // Auto-initialize a 4x4 session on first visit
  useEffect(() => {
    if (!session) {
      handleStartSession();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleStep = useCallback(async () => {
    if (!session || busy || session.state.status !== 'in_progress') {
      setIsPlaying(false);
      return;
    }
    setBusy(true);
    setErrorMsg('');
    try {
      const updated = await stepAISession(session.session_id);
      setSession(updated);
      setSelectedStepIdx(updated.decision_history.length - 1);
      if (updated.state.status !== 'in_progress') {
        setIsPlaying(false);
      }
    } catch (err) {
      setErrorMsg(err.message);
      setIsPlaying(false);
    } finally {
      setBusy(false);
    }
  }, [session, busy]);

  useEffect(() => {
    if (!isPlaying || !session || session.state.status !== 'in_progress') {
      return undefined;
    }
    const timer = setTimeout(() => {
      handleStep();
    }, speedMs);
    return () => clearTimeout(timer);
  }, [isPlaying, session, speedMs, handleStep]);

  const decisions = session?.decision_history || [];
  const activeIdx =
    selectedStepIdx !== null && decisions[selectedStepIdx]
      ? selectedStepIdx
      : decisions.length > 0
      ? decisions.length - 1
      : null;
  const activeDecision = activeIdx !== null ? decisions[activeIdx] : null;

  const displayedKnowledgeMap =
    activeDecision?.knowledge_map || session?.knowledge_map;
  const displayedPosition = activeDecision
    ? activeDecision.position
    : session?.state?.position || [0, 0];
  const displayedFacing = activeDecision
    ? activeDecision.facing
    : session?.state?.facing || 'EAST';

  const isGameOver = session?.state?.status !== 'in_progress';

  return (
    <div className="space-y-5">
      {/* Top Control Bar */}
      <div className="dungeon-panel rounded-2xl p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <BrainCircuit className="h-7 w-7 text-dungeon-emerald" />
            <div>
              <h1 className="text-2xl font-bold text-white">
                Autonomous AI & Knowledge Explorer
              </h1>
              <p className="text-xs text-slate-400">
                Observe propositional logic inference, uncertainty tracking, and step-by-step decisions.
              </p>
            </div>
          </div>

          {/* Simulation Controls */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={!session || isGameOver}
              onClick={() => setIsPlaying((p) => !p)}
              className="inline-flex items-center gap-1.5 rounded-xl bg-dungeon-gold px-4 py-2 text-xs font-semibold text-dungeon-charcoal hover:brightness-110 disabled:opacity-40"
            >
              {isPlaying ? (
                <>
                  <Pause className="h-3.5 w-3.5" /> Pause
                </>
              ) : (
                <>
                  <Play className="h-3.5 w-3.5" /> Play
                </>
              )}
            </button>

            <button
              type="button"
              disabled={!session || busy || isGameOver}
              onClick={handleStep}
              className="inline-flex items-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3.5 py-2 text-xs font-medium text-white hover:border-dungeon-gold/50 disabled:opacity-40"
            >
              <StepForward className="h-3.5 w-3.5" />
              Step
            </button>

            <button
              type="button"
              disabled={busy}
              onClick={handleStartSession}
              className="inline-flex items-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3.5 py-2 text-xs font-medium text-slate-200 hover:border-dungeon-gold/50"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              New Expedition
            </button>
          </div>
        </div>

        {/* Config + Speed + View Switcher */}
        <div className="mt-4 flex flex-wrap items-center justify-between gap-4 border-t border-dungeon-stone/60 pt-4 text-xs">
          <div className="flex flex-wrap items-center gap-3">
            <select
              value={gridSize}
              onChange={(e) => setGridSize(Number(e.target.value))}
              className="rounded-lg border border-dungeon-stone bg-dungeon-charcoal px-2.5 py-1.5 text-white"
            >
              <option value={4}>4 × 4</option>
              <option value={6}>6 × 6</option>
              <option value={8}>8 × 8</option>
            </select>

            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="rounded-lg border border-dungeon-stone bg-dungeon-charcoal px-2.5 py-1.5 text-white"
            >
              <option value="easy">Easy</option>
              <option value="normal">Normal</option>
              <option value="hard">Hard</option>
            </select>

            <input
              type="number"
              value={seedInput}
              onChange={(e) => setSeedInput(e.target.value)}
              placeholder="Seed (optional)"
              className="w-32 rounded-lg border border-dungeon-stone bg-dungeon-charcoal px-2.5 py-1.5 text-white"
            />

            <div className="flex items-center gap-2 text-slate-300">
              <Gauge className="h-3.5 w-3.5 text-dungeon-gold" />
              <span>Speed: {speedMs}ms</span>
              <input
                type="range"
                min={150}
                max={1500}
                step={50}
                value={speedMs}
                onChange={(e) => setSpeedMs(Number(e.target.value))}
                className="w-24 accent-dungeon-gold"
              />
            </div>
          </div>

          {/* View Switcher */}
          <div className="flex items-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-charcoal p-1">
            <button
              type="button"
              onClick={() => setViewMode('knowledge')}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                viewMode === 'knowledge'
                  ? 'bg-dungeon-emerald/20 text-dungeon-emerald'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              AI Knowledge View
            </button>
            <button
              type="button"
              disabled={!isGameOver}
              onClick={() => setViewMode('actual')}
              title={
                isGameOver
                  ? 'Post-game privileged game-engine ground-truth map'
                  : 'Locked while expedition is in progress to preserve partial observability'
              }
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                viewMode === 'actual'
                  ? 'bg-dungeon-gold/20 text-dungeon-gold'
                  : 'text-slate-400 hover:text-white disabled:opacity-40'
              }`}
            >
              {isGameOver ? (
                <Eye className="h-3.5 w-3.5" />
              ) : (
                <Lock className="h-3.5 w-3.5" />
              )}
              Actual Map (Post-Game Privileged View)
            </button>
          </div>
        </div>

        {session && (
          <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-slate-300">
            <span>
              Status:{' '}
              <strong
                className={
                  session.state.status === 'won'
                    ? 'text-dungeon-emerald'
                    : session.state.status === 'lost'
                    ? 'text-dungeon-danger'
                    : 'text-dungeon-gold'
                }
              >
                {session.state.status.toUpperCase()}
                {session.state.outcome_reason
                  ? ` (${session.state.outcome_reason})`
                  : ''}
              </strong>
            </span>
            <span>
              Score: <strong className="text-dungeon-gold">{session.state.score}</strong>
            </span>
            <span>
              Moves: <strong>{session.state.moves_count}</strong>
            </span>
            <span>
              Gold: <strong>{session.state.has_gold ? 'Collected' : 'Not yet'}</strong>
            </span>
          </div>
        )}
      </div>

      {errorMsg && (
        <div className="rounded-xl border border-dungeon-danger/50 bg-dungeon-danger/10 p-3 text-sm text-red-300">
          {errorMsg}
        </div>
      )}

      {/* 3-Column Tactical View: Grid | KB Inspector | Decision Timeline */}
      <div className="grid gap-5 xl:grid-cols-[1.1fr_0.9fr_1fr]">
        <div>
          {viewMode === 'actual' && session?.actual_map ? (
            <div className="space-y-2">
              <div className="rounded-lg border border-dungeon-gold/40 bg-dungeon-gold/10 px-3 py-1.5 text-center text-[11px] font-semibold text-dungeon-gold">
                Post-Game / Privileged Game-Engine View (Hidden from AI during play)
              </div>
              <DungeonGrid
                gameState={session.state}
                actualMap={session.actual_map}
                showFogOfWar={false}
                showTorchlight={true}
              />
            </div>
          ) : (
            <KnowledgeGrid
              knowledgeMap={displayedKnowledgeMap}
              agentPosition={displayedPosition}
              agentFacing={displayedFacing}
              hasGold={Boolean(session?.state?.has_gold)}
            />
          )}
        </div>

        <KBInspector
          knowledgeMap={displayedKnowledgeMap}
          activeDecision={activeDecision}
        />

        <DecisionTimeline
          decisions={decisions}
          selectedIndex={activeIdx}
          onSelectStep={(idx) => {
            setIsPlaying(false);
            setSelectedStepIdx(idx);
          }}
        />
      </div>
    </div>
  );
}
