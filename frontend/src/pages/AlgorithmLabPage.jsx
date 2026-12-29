import { useEffect, useMemo, useState } from 'react';
import {
  FlaskConical,
  Play,
  Pause,
  SkipBack,
  SkipForward,
  CheckCircle2,
  XCircle,
  Repeat,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from 'recharts';
import {
  compareAlgorithms,
  listAlgorithms,
  listExperiments,
  runExperiment,
  trainAndCompareRL,
} from '../services/api';
import DungeonGrid from '../components/board/DungeonGrid';

const DEFAULT_ALGS = [
  { id: 'bfs', label: 'Breadth-First Search (BFS)', uses_logic: false },
  { id: 'dfs', label: 'Depth-First Search (DFS)', uses_logic: false },
  { id: 'astar', label: 'A* Search', uses_logic: false },
  { id: 'gbfs', label: 'Greedy Best-First Search (GBFS)', uses_logic: false },
  { id: 'kb_agent', label: 'Knowledge-Based Agent', uses_logic: true },
];

export default function AlgorithmLabPage() {
  const [algorithms, setAlgorithms] = useState(DEFAULT_ALGS);
  const [selectedAlgs, setSelectedAlgs] = useState([
    'bfs',
    'dfs',
    'astar',
    'gbfs',
    'kb_agent',
  ]);
  const [gridSize, setGridSize] = useState(4);
  const [difficulty, setDifficulty] = useState('normal');
  const [seedInput, setSeedInput] = useState('42');
  const [numTrials, setNumTrials] = useState(5);
  const [experimentName, setExperimentName] = useState('BCS515B Algorithm Benchmark');

  const [comparison, setComparison] = useState(null);
  const [activeAlgId, setActiveAlgId] = useState('kb_agent');
  const [stepIdx, setStepIdx] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);

  const [experimentResult, setExperimentResult] = useState(null);
  const [pastExperiments, setPastExperiments] = useState([]);
  const [loadingCompare, setLoadingCompare] = useState(false);
  const [loadingExp, setLoadingExp] = useState(false);
  const [loadingRL, setLoadingRL] = useState(false);
  const [rlEpisodes, setRlEpisodes] = useState(80);
  const [rlResult, setRlResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    listAlgorithms()
      .then((res) => {
        if (res?.algorithms?.length) setAlgorithms(res.algorithms);
      })
      .catch(() => {});
    listExperiments()
      .then((res) => {
        if (res?.experiments) setPastExperiments(res.experiments);
      })
      .catch(() => {});
  }, []);

  const activeResult = useMemo(() => {
    if (!comparison?.results) return null;
    return (
      comparison.results.find((r) => r.algorithm === activeAlgId) ||
      comparison.results[0] ||
      null
    );
  }, [comparison, activeAlgId]);

  // Playback timer for visual algorithm execution
  useEffect(() => {
    if (!isPlaying || !activeResult?.steps?.length) return undefined;
    const timer = setInterval(() => {
      setStepIdx((prev) => {
        if (prev >= activeResult.steps.length - 1) {
          setIsPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, 350);
    return () => clearInterval(timer);
  }, [isPlaying, activeResult]);

  function toggleAlg(id) {
    setSelectedAlgs((prev) =>
      prev.includes(id)
        ? prev.length > 1
          ? prev.filter((item) => item !== id)
          : prev
        : [...prev, id]
    );
  }

  async function handleCompare() {
    setLoadingCompare(true);
    setErrorMsg('');
    setIsPlaying(false);
    try {
      const data = await compareAlgorithms({
        algorithms: selectedAlgs,
        grid_size: gridSize,
        difficulty,
        seed: seedInput !== '' ? Number(seedInput) : null,
      });
      setComparison(data);
      const firstId = data.results?.[0]?.algorithm || 'kb_agent';
      setActiveAlgId(
        data.results?.some((r) => r.algorithm === activeAlgId)
          ? activeAlgId
          : firstId
      );
      setStepIdx(0);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoadingCompare(false);
    }
  }

  async function handleRunExperiment() {
    setLoadingExp(true);
    setErrorMsg('');
    try {
      const data = await runExperiment({
        name: experimentName,
        algorithms: selectedAlgs,
        grid_size: gridSize,
        difficulty,
        num_trials: numTrials,
        base_seed: seedInput !== '' ? Number(seedInput) : null,
      });
      setExperimentResult(data);
      const hist = await listExperiments();
      if (hist?.experiments) setPastExperiments(hist.experiments);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoadingExp(false);
    }
  }

  async function handleTrainRL() {
    setLoadingRL(true);
    setErrorMsg('');
    try {
      const data = await trainAndCompareRL({
        grid_size: gridSize,
        difficulty,
        num_episodes: rlEpisodes,
        num_eval: 10,
        base_seed: seedInput !== '' ? Number(seedInput) : 42,
      });
      setRlResult(data);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoadingRL(false);
    }
  }

  const currentStep = activeResult?.steps?.[stepIdx] || null;
  const playbackGameState = useMemo(() => {
    if (!comparison || !activeResult) return null;
    const stepsSlice = activeResult.steps.slice(0, stepIdx + 1);
    const visited = [[0, 0], ...stepsSlice.map((s) => s.position)];
    return {
      grid_size: comparison.grid_size,
      position: currentStep ? currentStep.position : [0, 0],
      facing: currentStep ? currentStep.facing : 'EAST',
      visited_cells: visited,
      percept: currentStep
        ? currentStep.percept
        : { breeze: false, stench: false, glitter: false },
      has_gold:
        activeResult.gold_collected &&
        stepsSlice.some((s) => s.action === 'GRAB'),
      wumpus_killed:
        activeResult.wumpus_killed &&
        stepsSlice.some((s) => s.percept?.scream),
    };
  }, [comparison, activeResult, stepIdx, currentStep]);

  return (
    <div className="space-y-6">
      {/* Header & Controls */}
      <div className="dungeon-panel rounded-2xl p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <FlaskConical className="h-7 w-7 text-sky-400" />
            <div>
              <h1 className="text-2xl font-bold text-white">
                Algorithm Laboratory
              </h1>
              <p className="text-xs text-slate-400">
                Fair, identical-seed comparison of uninformed search, heuristic search, and propositional logic.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              disabled={loadingCompare}
              onClick={handleCompare}
              className="inline-flex items-center gap-2 rounded-xl bg-dungeon-gold px-4 py-2.5 text-xs font-semibold text-dungeon-charcoal hover:brightness-110 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {loadingCompare ? 'Running Comparison...' : 'Compare on Same Seed'}
            </button>

            <button
              type="button"
              disabled={loadingExp}
              onClick={handleRunExperiment}
              className="inline-flex items-center gap-2 rounded-xl border border-sky-400/50 bg-sky-500/15 px-4 py-2.5 text-xs font-semibold text-sky-300 hover:bg-sky-500/25 disabled:opacity-50"
            >
              <Repeat className="h-4 w-4" />
              {loadingExp
                ? `Running ${numTrials} Trials...`
                : `Run ${numTrials}-Trial Experiment`}
            </button>
          </div>
        </div>

        {errorMsg && (
          <div className="mt-4 rounded-xl border border-dungeon-danger/50 bg-dungeon-danger/10 p-3 text-sm text-red-300">
            {errorMsg}
          </div>
        )}

        {/* Configuration Grid */}
        <div className="mt-5 grid gap-4 md:grid-cols-4">
          <div>
            <label className="text-[11px] font-semibold uppercase text-slate-400">
              Grid Size
            </label>
            <select
              value={gridSize}
              onChange={(e) => setGridSize(Number(e.target.value))}
              className="mt-1 w-full rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
            >
              <option value={4}>4 × 4</option>
              <option value={6}>6 × 6</option>
              <option value={8}>8 × 8</option>
            </select>
          </div>

          <div>
            <label className="text-[11px] font-semibold uppercase text-slate-400">
              Difficulty
            </label>
            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="mt-1 w-full rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
            >
              <option value="easy">Easy</option>
              <option value="normal">Normal</option>
              <option value="hard">Hard</option>
            </select>
          </div>

          <div>
            <label className="text-[11px] font-semibold uppercase text-slate-400">
              Map Seed
            </label>
            <input
              type="number"
              value={seedInput}
              onChange={(e) => setSeedInput(e.target.value)}
              placeholder="Random"
              className="mt-1 w-full rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
            />
          </div>

          <div>
            <label className="text-[11px] font-semibold uppercase text-slate-400">
              Experiment Trials
            </label>
            <input
              type="number"
              min={1}
              max={50}
              value={numTrials}
              onChange={(e) => setNumTrials(Number(e.target.value))}
              className="mt-1 w-full rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
            />
          </div>
        </div>

        {/* Algorithm Selection Pills */}
        <div className="mt-4 flex flex-wrap gap-2">
          {algorithms.map((alg) => {
            const active = selectedAlgs.includes(alg.id);
            return (
              <button
                key={alg.id}
                type="button"
                onClick={() => toggleAlg(alg.id)}
                className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                  active
                    ? 'border-dungeon-gold bg-dungeon-gold/15 text-dungeon-gold'
                    : 'border-dungeon-stone bg-dungeon-charcoal text-slate-400 hover:text-white'
                }`}
              >
                {alg.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Single-Seed Comparison Table & Visual Execution */}
      {comparison && (
        <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
          <div className="dungeon-panel rounded-2xl p-5">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-base font-bold text-white">
                Seed #{comparison.seed} Results
              </h2>
              <span className="text-xs text-slate-400">
                Click a row to visualize its execution
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-dungeon-stone text-slate-400">
                    <th className="py-2 pr-2">Algorithm</th>
                    <th className="py-2 px-2">Outcome</th>
                    <th className="py-2 px-2">Score</th>
                    <th className="py-2 px-2">Path</th>
                    <th className="py-2 px-2">Nodes</th>
                    <th className="py-2 px-2">Mem (KB)</th>
                    <th className="py-2 pl-2">Time (ms)</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.results.map((r) => (
                    <tr
                      key={r.algorithm}
                      onClick={() => {
                        setActiveAlgId(r.algorithm);
                        setStepIdx(0);
                        setIsPlaying(false);
                      }}
                      className={`cursor-pointer border-b border-dungeon-stone/40 transition ${
                        activeAlgId === r.algorithm
                          ? 'bg-dungeon-gold/10 text-white'
                          : 'text-slate-300 hover:bg-dungeon-navy/60'
                      }`}
                    >
                      <td className="py-2.5 pr-2 font-semibold">{r.label}</td>
                      <td className="py-2.5 px-2">
                        {r.won ? (
                          <span className="inline-flex items-center gap-1 text-dungeon-emerald">
                            <CheckCircle2 className="h-3.5 w-3.5" /> Won
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-dungeon-danger">
                            <XCircle className="h-3.5 w-3.5" /> {r.outcome_reason}
                          </span>
                        )}
                      </td>
                      <td className="py-2.5 px-2 font-mono text-dungeon-gold">
                        {r.score}
                      </td>
                      <td className="py-2.5 px-2 font-mono">{r.path_length}</td>
                      <td className="py-2.5 px-2 font-mono">{r.nodes_expanded}</td>
                      <td className="py-2.5 px-2 font-mono">
                        {(r.peak_memory_bytes / 1024).toFixed(1)}
                      </td>
                      <td className="py-2.5 pl-2 font-mono">
                        {r.execution_time_ms.toFixed(2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Visual Execution Playback */}
          <div className="dungeon-panel space-y-4 rounded-2xl p-5">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-white">
                  {activeResult?.label}
                </h2>
                <p className="text-xs text-slate-400">
                  Step {activeResult?.steps?.length ? stepIdx + 1 : 0} of{' '}
                  {activeResult?.steps?.length || 0}
                </p>
              </div>
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setStepIdx((i) => Math.max(0, i - 1))}
                  className="rounded-lg border border-dungeon-stone bg-dungeon-charcoal p-2 text-slate-300 hover:text-white"
                >
                  <SkipBack className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => setIsPlaying((p) => !p)}
                  className="rounded-lg bg-dungeon-gold p-2 text-dungeon-charcoal"
                >
                  {isPlaying ? (
                    <Pause className="h-3.5 w-3.5" />
                  ) : (
                    <Play className="h-3.5 w-3.5" />
                  )}
                </button>
                <button
                  type="button"
                  onClick={() =>
                    setStepIdx((i) =>
                      Math.min((activeResult?.steps?.length || 1) - 1, i + 1)
                    )
                  }
                  className="rounded-lg border border-dungeon-stone bg-dungeon-charcoal p-2 text-slate-300 hover:text-white"
                >
                  <SkipForward className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>

            {playbackGameState && (
              <DungeonGrid
                gameState={playbackGameState}
                actualMap={comparison.actual_map}
                showFogOfWar={false}
                showTorchlight={true}
              />
            )}

            {currentStep && (
              <div className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal/80 p-3 text-xs">
                <span className="font-semibold text-dungeon-gold">
                  {currentStep.action}:
                </span>{' '}
                <span className="text-slate-300">{currentStep.reason}</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Multi-Trial Experiment Summary & Chart */}
      {experimentResult && (
        <div className="dungeon-panel space-y-5 rounded-2xl p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-bold text-white">
                {experimentResult.name} ({experimentResult.num_trials} Trials)
              </h2>
              <p className="text-xs text-slate-400">
                Base Seed {experimentResult.base_seed} • {experimentResult.grid_size}×
                {experimentResult.grid_size} {experimentResult.difficulty}
              </p>
            </div>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={experimentResult.summary}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2A3142" />
                <XAxis dataKey="algorithm" stroke="#94A3B8" fontSize={12} />
                <YAxis stroke="#94A3B8" fontSize={12} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#151A26',
                    borderColor: '#2A3142',
                    color: '#E2E8F0',
                  }}
                />
                <Legend />
                <Bar dataKey="win_rate" name="Win Rate (%)" fill="#10B981" />
                <Bar dataKey="gold_rate" name="Gold Rate (%)" fill="#D4AF37" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Optional Q-Learning (RL) vs Knowledge-Based Agent Extension */}
      <div className="dungeon-panel space-y-4 rounded-2xl p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-white">
              Q-Learning (RL) vs. Knowledge-Based Agent
            </h2>
            <p className="text-xs text-slate-400">
              Train an independent tabular Q-learning agent (epsilon-greedy) and evaluate against the logical KB Agent on identical seeds.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <input
              type="number"
              min={10}
              max={300}
              value={rlEpisodes}
              onChange={(e) => setRlEpisodes(Number(e.target.value))}
              className="w-24 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
              title="Training Episodes"
            />
            <button
              type="button"
              disabled={loadingRL}
              onClick={handleTrainRL}
              className="rounded-xl border border-purple-400/50 bg-purple-500/15 px-4 py-2 text-xs font-semibold text-purple-300 hover:bg-purple-500/25 disabled:opacity-50"
            >
              {loadingRL ? 'Training Q-Table...' : `Train ${rlEpisodes} Episodes & Compare`}
            </button>
          </div>
        </div>

        {rlResult && (
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="h-64">
              <p className="mb-2 text-xs font-semibold text-slate-300">
                RL Learning Curve (10-Episode Moving Avg Reward & Win Rate)
              </p>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={rlResult.learning_curve}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#2A3142" />
                  <XAxis dataKey="episode" stroke="#94A3B8" fontSize={11} />
                  <YAxis stroke="#94A3B8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: '#151A26', borderColor: '#2A3142' }} />
                  <Legend />
                  <Line type="monotone" dataKey="reward_ma" name="Reward (MA)" stroke="#D4AF37" dot={false} strokeWidth={2} />
                  <Line type="monotone" dataKey="win_rate_ma" name="Win Rate % (MA)" stroke="#10B981" dot={false} strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>

            <div className="space-y-3">
              <p className="text-xs text-slate-400">
                Q-States Learned: <strong className="text-white">{rlResult.q_table_stats.states_learned}</strong> • Final Epsilon:{' '}
                <strong className="text-dungeon-gold">{rlResult.q_table_stats.epsilon_final}</strong>
              </p>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-dungeon-stone text-slate-400">
                      <th className="py-2">Agent</th>
                      <th className="py-2">Win Rate</th>
                      <th className="py-2">Gold Rate</th>
                      <th className="py-2">Avg Score</th>
                      <th className="py-2">Avg Moves</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rlResult.comparison.map((row) => (
                      <tr key={row.algorithm} className="border-b border-dungeon-stone/40 text-slate-200">
                        <td className="py-2 font-semibold">{row.label}</td>
                        <td className="py-2 text-dungeon-emerald">{row.win_rate}%</td>
                        <td className="py-2 text-dungeon-gold">{row.gold_rate}%</td>
                        <td className="py-2 font-mono">{row.avg_score}</td>
                        <td className="py-2 font-mono">{row.avg_moves}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Past Experiments */}
      {pastExperiments.length > 0 && (
        <div className="dungeon-panel rounded-2xl p-5">
          <h2 className="mb-3 text-base font-bold text-white">
            Saved Benchmark Experiments
          </h2>
          <div className="space-y-2 text-xs">
            {pastExperiments.slice(0, 5).map((exp) => (
              <div
                key={exp.id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-dungeon-stone/60 bg-dungeon-charcoal/70 px-4 py-2.5"
              >
                <div>
                  <span className="font-semibold text-white">{exp.name}</span>
                  <span className="ml-2 text-slate-400">
                    {exp.grid_size}×{exp.grid_size} • {exp.difficulty} • {exp.num_trials} trials
                  </span>
                </div>
                <span className="text-slate-400">
                  {exp.algorithms.join(', ')}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
