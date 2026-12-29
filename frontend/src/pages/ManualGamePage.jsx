import { useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Compass,
  Shield,
  Flame,
  Skull,
  Play,
  RotateCcw,
  Eye,
  EyeOff,
  SlidersHorizontal,
} from 'lucide-react';
import {
  createNewGame,
  getGameState,
  sendGameAction,
} from '../services/api';
import { useSettings } from '../context/SettingsContext';
import { playSound } from '../utils/sound';
import DungeonGrid from '../components/board/DungeonGrid';
import GameHUD from '../components/board/GameHUD';
import OutcomeModal from '../components/modals/OutcomeModal';

const GRID_OPTIONS = [
  { size: 4, label: '4 × 4', desc: 'Classic Tactical Cave' },
  { size: 6, label: '6 × 6', desc: 'Expanded Catacombs' },
  { size: 8, label: '8 × 8', desc: 'Deep Abyssal Labyrinth' },
];

const DIFFICULTY_OPTIONS = [
  { id: 'easy', label: 'Easy', desc: '12% pit density', icon: Shield, color: 'text-dungeon-emerald' },
  { id: 'normal', label: 'Normal', desc: '18% pit density', icon: Flame, color: 'text-dungeon-gold' },
  { id: 'hard', label: 'Hard', desc: '25% pit density', icon: Skull, color: 'text-dungeon-danger' },
];

export default function ManualGamePage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const { settings } = useSettings();

  const [gridSize, setGridSize] = useState(settings.default_grid_size || 4);
  const [difficulty, setDifficulty] = useState(settings.default_difficulty || 'normal');
  const [seedInput, setSeedInput] = useState('');

  const [sessionId, setSessionId] = useState(null);
  const [gameState, setGameState] = useState(null);
  const [actualMap, setActualMap] = useState(null);
  const [cellPercepts, setCellPercepts] = useState({});
  const [elapsedMs, setElapsedMs] = useState(0);
  const [busy, setBusy] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [toast, setToast] = useState('');
  const [showFog, setShowFog] = useState(settings.show_fog_of_war);

  const timerRef = useRef(null);
  const elapsedRef = useRef(0);

  useEffect(() => {
    setShowFog(settings.show_fog_of_war);
  }, [settings.show_fog_of_war]);

  // Restore session if ?session=ID is present
  useEffect(() => {
    const paramSession = searchParams.get('session');
    if (paramSession && paramSession !== sessionId) {
      setBusy(true);
      getGameState(paramSession)
        .then((data) => {
          setSessionId(data.session_id);
          setGameState(data.state);
          setActualMap(data.actual_map);
          setDifficulty(data.difficulty || 'normal');
          const ms = data.elapsed_ms || 0;
          setElapsedMs(ms);
          elapsedRef.current = ms;
          const [px, py] = data.state.position;
          setCellPercepts({ [`${px},${py}`]: data.state.percept });
        })
        .catch((err) => setErrorMsg(err.message))
        .finally(() => setBusy(false));
    }
  }, [searchParams, sessionId]);

  // Live game timer while in_progress
  useEffect(() => {
    if (gameState?.status === 'in_progress') {
      timerRef.current = setInterval(() => {
        elapsedRef.current += 250;
        setElapsedMs(elapsedRef.current);
      }, 250);
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [gameState?.status]);

  function showNotification(msg) {
    setToast(msg);
    setTimeout(() => {
      setToast((prev) => (prev === msg ? '' : prev));
    }, 2600);
  }

  async function startExpedition(customSeed = seedInput) {
    setBusy(true);
    setErrorMsg('');
    try {
      const payload = {
        mode: 'manual',
        grid_size: gridSize,
        difficulty,
        seed: customSeed !== '' ? Number(customSeed) : null,
      };
      const data = await createNewGame(payload);
      setSessionId(data.session_id);
      setGameState(data.state);
      setActualMap(null);
      elapsedRef.current = 0;
      setElapsedMs(0);
      const [px, py] = data.state.position;
      setCellPercepts({ [`${px},${py}`]: data.state.percept });
      setSearchParams({ session: data.session_id });
      showNotification('Entered the dungeon. Watch your percepts!');
    } catch (err) {
      setErrorMsg(err.message || 'Failed to start game.');
    } finally {
      setBusy(false);
    }
  }

  const handleAction = useCallback(
    async (action) => {
      if (!sessionId || busy || gameState?.status !== 'in_progress') return;
      setBusy(true);
      setErrorMsg('');

      try {
        const data = await sendGameAction(sessionId, action, elapsedRef.current);
        const nextState = data.state;
        setGameState(nextState);
        if (data.actual_map) {
          setActualMap(data.actual_map);
        }

        const [px, py] = nextState.position;
        setCellPercepts((prev) => ({
          ...prev,
          [`${px},${py}`]: nextState.percept,
        }));

        // Sound & feedback notifications
        const { sound_enabled, sound_volume } = settings;
        const p = nextState.percept;

        if (nextState.status === 'won') {
          playSound('victory', sound_enabled, sound_volume);
        } else if (nextState.status === 'lost') {
          playSound('defeat', sound_enabled, sound_volume);
        } else if (p.scream) {
          playSound('scream', sound_enabled, sound_volume);
          showNotification('A terrible Wumpus scream echoes through the cave!');
        } else if (p.bump) {
          playSound('bump', sound_enabled, sound_volume);
          showNotification('Thud! You bumped into a stone wall.');
        } else if (action === 'GRAB' && nextState.has_gold) {
          playSound('grab', sound_enabled, sound_volume);
          showNotification('Gold secured! Return to (0,0) and Climb to escape.');
        } else if (action === 'SHOOT') {
          playSound('shoot', sound_enabled, sound_volume);
          showNotification('Arrow loosed into the darkness.');
        } else if (action === 'TURN_LEFT' || action === 'TURN_RIGHT') {
          playSound('turn', sound_enabled, sound_volume);
        } else {
          playSound('move', sound_enabled, sound_volume);
          if (p.glitter) showNotification('Something glitters at your feet!');
          else if (p.stench && p.breeze)
            showNotification('You sense both a cold Breeze and a foul Stench!');
          else if (p.breeze) showNotification('You feel a cold Breeze nearby.');
          else if (p.stench) showNotification('A foul Stench lingers nearby.');
        }
      } catch (err) {
        setErrorMsg(err.message);
      } finally {
        setBusy(false);
      }
    },
    [sessionId, busy, gameState?.status, settings]
  );

  // Keyboard controls
  useEffect(() => {
    if (!gameState || gameState.status !== 'in_progress') return;

    function onKeyDown(e) {
      if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
      const key = e.key.toLowerCase();
      if (key === 'w' || e.key === 'ArrowUp') {
        e.preventDefault();
        handleAction('MOVE_FORWARD');
      } else if (key === 'a' || e.key === 'ArrowLeft') {
        e.preventDefault();
        handleAction('TURN_LEFT');
      } else if (key === 'd' || e.key === 'ArrowRight') {
        e.preventDefault();
        handleAction('TURN_RIGHT');
      } else if (key === 'g') {
        e.preventDefault();
        handleAction('GRAB');
      } else if (key === 'f' || e.key === ' ') {
        e.preventDefault();
        handleAction('SHOOT');
      } else if (key === 'c') {
        e.preventDefault();
        handleAction('CLIMB');
      }
    }

    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [gameState, handleAction]);

  function resetToSetup() {
    setSessionId(null);
    setGameState(null);
    setActualMap(null);
    setSearchParams({});
  }

  // 1. Game Selection & Difficulty Screen
  if (!gameState) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="mx-auto max-w-3xl space-y-6"
      >
        <div className="dungeon-panel rounded-2xl p-6 sm:p-8">
          <div className="flex items-center gap-3">
            <Compass className="h-7 w-7 text-dungeon-gold" />
            <div>
              <h1 className="text-2xl font-bold text-white">
                Expedition Setup
              </h1>
              <p className="text-sm text-slate-400">
                Choose dungeon dimensions, hazard difficulty, and optional seed.
              </p>
            </div>
          </div>

          {errorMsg && (
            <div className="mt-4 rounded-xl border border-dungeon-danger/50 bg-dungeon-danger/10 p-3 text-sm text-red-300">
              {errorMsg}
            </div>
          )}

          {/* Grid Size Selection */}
          <div className="mt-6">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Dungeon Grid Size
            </label>
            <div className="mt-2 grid gap-3 sm:grid-cols-3">
              {GRID_OPTIONS.map((opt) => (
                <button
                  key={opt.size}
                  type="button"
                  onClick={() => setGridSize(opt.size)}
                  className={`rounded-xl border p-4 text-left transition ${
                    gridSize === opt.size
                      ? 'border-dungeon-gold bg-dungeon-gold/10 shadow-torch'
                      : 'border-dungeon-stone bg-dungeon-charcoal/70 hover:border-slate-500'
                  }`}
                >
                  <p className="text-lg font-bold text-white">{opt.label}</p>
                  <p className="mt-0.5 text-xs text-slate-400">{opt.desc}</p>
                </button>
              ))}
            </div>
          </div>

          {/* Difficulty Selection */}
          <div className="mt-6">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Difficulty Level
            </label>
            <div className="mt-2 grid gap-3 sm:grid-cols-3">
              {DIFFICULTY_OPTIONS.map((opt) => {
                const Icon = opt.icon;
                return (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setDifficulty(opt.id)}
                    className={`rounded-xl border p-4 text-left transition ${
                      difficulty === opt.id
                        ? 'border-dungeon-gold bg-dungeon-gold/10 shadow-torch'
                        : 'border-dungeon-stone bg-dungeon-charcoal/70 hover:border-slate-500'
                    }`}
                  >
                    <Icon className={`h-5 w-5 ${opt.color}`} />
                    <p className="mt-2 text-base font-bold text-white">
                      {opt.label}
                    </p>
                    <p className="text-xs text-slate-400">{opt.desc}</p>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Optional Seed */}
          <div className="mt-6">
            <label
              htmlFor="seed-input"
              className="text-xs font-semibold uppercase tracking-wider text-slate-400"
            >
              Random Seed (Optional)
            </label>
            <input
              id="seed-input"
              type="number"
              value={seedInput}
              onChange={(e) => setSeedInput(e.target.value)}
              placeholder="Leave blank for random cave"
              className="mt-2 w-full rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:border-dungeon-gold focus:outline-none"
            />
          </div>

          <div className="mt-7 flex justify-end">
            <button
              type="button"
              disabled={busy}
              onClick={() => startExpedition()}
              className="inline-flex items-center gap-2 rounded-xl bg-dungeon-gold px-6 py-3 text-sm font-semibold text-dungeon-charcoal transition hover:brightness-110 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {busy ? 'Generating Cave...' : 'Enter Dungeon'}
            </button>
          </div>
        </div>
      </motion.div>
    );
  }

  // 2. Interactive Game Arena
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">
            Manual Dungeon Exploration
          </h1>
          <p className="text-xs text-slate-400">
            Session {sessionId?.slice(0, 8)} • Use WASD / Arrow Keys, G (Grab), F (Shoot), C (Climb)
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setShowFog((prev) => !prev)}
            className="inline-flex items-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-navy px-3 py-2 text-xs font-medium text-slate-200 hover:border-dungeon-gold/50"
          >
            {showFog ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
            {showFog ? 'Fog: On' : 'Fog: Off'}
          </button>
          <button
            type="button"
            onClick={() => startExpedition('')}
            className="inline-flex items-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-navy px-3 py-2 text-xs font-medium text-slate-200 hover:border-dungeon-gold/50"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            New Cave
          </button>
          <button
            type="button"
            onClick={resetToSetup}
            className="inline-flex items-center gap-1.5 rounded-xl border border-dungeon-stone bg-dungeon-navy px-3 py-2 text-xs font-medium text-slate-200 hover:border-dungeon-gold/50"
          >
            <SlidersHorizontal className="h-3.5 w-3.5" />
            Setup
          </button>
        </div>
      </div>

      {/* Floating Notification Banner */}
      <AnimatePresence>
        {toast && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="rounded-xl border border-dungeon-gold/40 bg-dungeon-navy/95 px-4 py-2.5 text-sm font-medium text-dungeon-gold shadow-torch"
          >
            {toast}
          </motion.div>
        )}
      </AnimatePresence>

      {errorMsg && (
        <div className="rounded-xl border border-dungeon-danger/50 bg-dungeon-danger/10 p-3 text-sm text-red-300">
          {errorMsg}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-[1fr_340px]">
        <DungeonGrid
          gameState={gameState}
          cellPercepts={cellPercepts}
          actualMap={actualMap}
          showFogOfWar={showFog}
          showTorchlight={settings.show_torchlight}
        />

        <GameHUD
          gameState={gameState}
          elapsedMs={elapsedMs}
          onAction={handleAction}
          disabled={busy || gameState.status !== 'in_progress'}
          difficulty={difficulty}
        />
      </div>

      <OutcomeModal
        gameState={gameState}
        elapsedMs={elapsedMs}
        onPlayAgain={() => startExpedition('')}
        onChangeSetup={resetToSetup}
        onMainMenu={() => navigate('/')}
      />
    </div>
  );
}
