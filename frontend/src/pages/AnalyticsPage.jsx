import { useCallback, useEffect, useState } from 'react';
import {
  BarChart3,
  RefreshCw,
  Filter,
  FlaskConical,
  Info,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { getAnalyticsOverview, runExperiment } from '../services/api';

const PIE_COLORS = ['#10B981', '#EF4444', '#D4AF37', '#38BDF8', '#A855F7'];

const KPI_DEFINITIONS = [
  { key: 'total_games', label: 'Total Games', desc: 'All recorded sessions matching filters.' },
  { key: 'successful_games', label: 'Successful Games', desc: 'Expeditions won by escaping with gold.' },
  { key: 'failed_games', label: 'Failed Games', desc: 'Deaths by pit/Wumpus or incomplete exits.' },
  { key: 'success_rate', label: 'Success Rate', suffix: '%', desc: 'Percentage of games won.' },
  { key: 'survival_rate', label: 'Survival Rate', suffix: '%', desc: 'Games ended without dying to hazards.' },
  { key: 'gold_collection_rate', label: 'Gold Collection Rate', suffix: '%', desc: 'Sessions where gold was grabbed.' },
  { key: 'avg_moves', label: 'Avg Moves', desc: 'Mean actions taken per expedition.' },
  { key: 'avg_execution_time_ms', label: 'Avg Execution Time', suffix: ' ms', desc: 'Mean runtime per session.' },
  { key: 'avg_explored_cells', label: 'Avg Cells Explored', desc: 'Mean unique dungeon tiles visited.' },
];

const INITIAL_FILTERS = {
  algorithm: 'all',
  grid_size: 'all',
  difficulty: 'all',
  experiment_id: 'all',
  date_from: '',
  date_to: '',
};

export default function AnalyticsPage() {
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState('');

  // Experiment Manager state
  const [expName, setExpName] = useState('Reproducible Seed Benchmark');
  const [expGrid, setExpGrid] = useState(4);
  const [expDiff, setExpDiff] = useState('normal');
  const [expTrials, setExpTrials] = useState(5);
  const [expSeed, setExpSeed] = useState('100');
  const [expAlgs, setExpAlgs] = useState(['bfs', 'dfs', 'astar', 'gbfs', 'kb_agent']);
  const [runningExp, setRunningExp] = useState(false);

  const fetchOverview = useCallback(async (activeFilters) => {
    setLoading(true);
    setErrorMsg('');
    try {
      const res = await getAnalyticsOverview(activeFilters);
      setData(res);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchOverview(filters);
  }, [filters, fetchOverview]);

  async function handleRunExperiment(e) {
    e.preventDefault();
    setRunningExp(true);
    setErrorMsg('');
    try {
      const created = await runExperiment({
        name: expName,
        grid_size: expGrid,
        difficulty: expDiff,
        num_trials: expTrials,
        base_seed: expSeed !== '' ? Number(expSeed) : null,
        algorithms: expAlgs,
      });
      setFilters((prev) => ({
        ...prev,
        experiment_id: created.experiment_id,
        grid_size: String(expGrid),
      }));
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setRunningExp(false);
    }
  }

  function toggleExpAlg(algId) {
    setExpAlgs((prev) =>
      prev.includes(algId)
        ? prev.length > 1
          ? prev.filter((a) => a !== algId)
          : prev
        : [...prev, algId]
    );
  }

  const summary = data?.summary || {};
  const comparison = data?.algorithm_comparison || [];
  const trends = data?.trends || [];
  const outcomes = data?.outcome_distribution || [];
  const heatmap = data?.heatmap || { grid_size: 4, max_visits: 0, cells: [] };
  const experiments = data?.experiments || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="dungeon-panel flex flex-wrap items-center justify-between gap-4 rounded-2xl p-6">
        <div className="flex items-center gap-3">
          <BarChart3 className="h-7 w-7 text-purple-400" />
          <div>
            <h1 className="text-2xl font-bold text-white">
              AI Analytics Dashboard
            </h1>
            <p className="text-xs text-slate-400">
              Real-time metrics computed directly from SQLite sessions, steps, and benchmark experiments.
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={() => fetchOverview(filters)}
          className="inline-flex items-center gap-2 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-4 py-2 text-xs font-medium text-slate-200 hover:border-dungeon-gold/50"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
          Refresh Data
        </button>
      </div>

      {errorMsg && (
        <div className="rounded-xl border border-dungeon-danger/50 bg-dungeon-danger/10 p-3 text-sm text-red-300">
          {errorMsg}
        </div>
      )}

      {/* Filters Bar */}
      <div className="dungeon-panel rounded-2xl p-5">
        <div className="mb-3 flex items-center justify-between">
          <span className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-slate-400">
            <Filter className="h-3.5 w-3.5 text-dungeon-gold" /> Analytics Filters
          </span>
          <button
            type="button"
            onClick={() => setFilters(INITIAL_FILTERS)}
            className="text-xs text-dungeon-gold hover:underline"
          >
            Reset Filters
          </button>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
          <select
            value={filters.algorithm}
            onChange={(e) => setFilters({ ...filters, algorithm: e.target.value })}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          >
            <option value="all">All Algorithms</option>
            <option value="kb_agent">Knowledge-Based Agent</option>
            <option value="bfs">BFS</option>
            <option value="dfs">DFS</option>
            <option value="astar">A*</option>
            <option value="gbfs">GBFS</option>
            <option value="human">Manual (Human)</option>
          </select>

          <select
            value={filters.grid_size}
            onChange={(e) => setFilters({ ...filters, grid_size: e.target.value })}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          >
            <option value="all">All Grid Sizes</option>
            <option value="4">4 × 4</option>
            <option value="6">6 × 6</option>
            <option value="8">8 × 8</option>
          </select>

          <select
            value={filters.difficulty}
            onChange={(e) => setFilters({ ...filters, difficulty: e.target.value })}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          >
            <option value="all">All Difficulties</option>
            <option value="easy">Easy</option>
            <option value="normal">Normal</option>
            <option value="hard">Hard</option>
          </select>

          <select
            value={filters.experiment_id}
            onChange={(e) => setFilters({ ...filters, experiment_id: e.target.value })}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          >
            <option value="all">All Experiments</option>
            {experiments.map((exp) => (
              <option key={exp.id} value={exp.id}>
                {exp.name} ({exp.num_trials}t)
              </option>
            ))}
          </select>

          <input
            type="date"
            value={filters.date_from}
            onChange={(e) => setFilters({ ...filters, date_from: e.target.value })}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
            title="From Date"
          />

          <input
            type="date"
            value={filters.date_to}
            onChange={(e) => setFilters({ ...filters, date_to: e.target.value })}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
            title="To Date"
          />
        </div>
      </div>

      {/* 9 KPI Cards with Explanations */}
      <div className="grid gap-3 sm:grid-cols-3 lg:grid-cols-5">
        {KPI_DEFINITIONS.map((kpi) => (
          <div
            key={kpi.key}
            className="dungeon-panel rounded-xl p-4"
            title={kpi.desc}
          >
            <div className="flex items-center justify-between text-[11px] text-slate-400">
              <span>{kpi.label}</span>
              <Info className="h-3 w-3 text-slate-500" />
            </div>
            <p className="mt-1 text-xl font-bold text-white">
              {summary[kpi.key] ?? 0}
              {kpi.suffix || ''}
            </p>
            <p className="mt-1 text-[10px] text-slate-500">{kpi.desc}</p>
          </div>
        ))}
      </div>

      {/* Experiment Manager */}
      <form
        onSubmit={handleRunExperiment}
        className="dungeon-panel space-y-4 rounded-2xl p-5"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <FlaskConical className="h-5 w-5 text-dungeon-gold" />
            <h2 className="text-base font-bold text-white">
              Experiment Manager (Reproducible Multi-Trial Runner)
            </h2>
          </div>
          <button
            type="submit"
            disabled={runningExp}
            className="rounded-xl bg-dungeon-gold px-4 py-2 text-xs font-semibold text-dungeon-charcoal hover:brightness-110 disabled:opacity-50"
          >
            {runningExp ? 'Executing Trials...' : 'Run & Analyze Experiment'}
          </button>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <input
            type="text"
            value={expName}
            onChange={(e) => setExpName(e.target.value)}
            placeholder="Experiment Name"
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          />
          <select
            value={expGrid}
            onChange={(e) => setExpGrid(Number(e.target.value))}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          >
            <option value={4}>4 × 4 Grid</option>
            <option value={6}>6 × 6 Grid</option>
            <option value={8}>8 × 8 Grid</option>
          </select>
          <select
            value={expDiff}
            onChange={(e) => setExpDiff(e.target.value)}
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          >
            <option value="easy">Easy</option>
            <option value="normal">Normal</option>
            <option value="hard">Hard</option>
          </select>
          <input
            type="number"
            min={1}
            max={50}
            value={expTrials}
            onChange={(e) => setExpTrials(Number(e.target.value))}
            placeholder="Trials"
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          />
          <input
            type="number"
            value={expSeed}
            onChange={(e) => setExpSeed(e.target.value)}
            placeholder="Base Seed"
            className="rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2 text-xs text-white"
          />
        </div>

        <div className="flex flex-wrap gap-2">
          {['bfs', 'dfs', 'astar', 'gbfs', 'kb_agent'].map((alg) => (
            <button
              key={alg}
              type="button"
              onClick={() => toggleExpAlg(alg)}
              className={`rounded-lg border px-2.5 py-1 text-[11px] font-medium ${
                expAlgs.includes(alg)
                  ? 'border-dungeon-emerald bg-dungeon-emerald/15 text-dungeon-emerald'
                  : 'border-dungeon-stone bg-dungeon-charcoal text-slate-400'
              }`}
            >
              {alg}
            </button>
          ))}
        </div>
      </form>

      {/* Charts Grid */}
      {summary.total_games === 0 ? (
        <div className="dungeon-panel rounded-2xl p-10 text-center text-sm text-slate-400">
          No recorded sessions match the current filters. Run an experiment above or play an expedition to populate analytics.
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          {/* 1. Bar Chart: Win Rate & Gold Rate by Algorithm */}
          <div className="dungeon-panel rounded-2xl p-5">
            <h3 className="text-sm font-bold text-white">
              Algorithm Success & Gold Collection Rates (%)
            </h3>
            <p className="mb-3 text-[11px] text-slate-400">
              Compares how reliably each algorithm secures gold and escapes alive.
            </p>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={comparison}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#2A3142" />
                  <XAxis dataKey="algorithm" stroke="#94A3B8" fontSize={11} />
                  <YAxis stroke="#94A3B8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: '#151A26', borderColor: '#2A3142' }} />
                  <Legend />
                  <Bar dataKey="win_rate" name="Win Rate (%)" fill="#10B981" />
                  <Bar dataKey="gold_rate" name="Gold Rate (%)" fill="#D4AF37" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* 2. Performance Comparison Chart: Avg Score & Avg Moves */}
          <div className="dungeon-panel rounded-2xl p-5">
            <h3 className="text-sm font-bold text-white">
              Algorithm Performance Comparison (Avg Score & Moves)
            </h3>
            <p className="mb-3 text-[11px] text-slate-400">
              Higher score reflects gold recovery with minimal deaths and efficient paths.
            </p>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={comparison}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#2A3142" />
                  <XAxis dataKey="algorithm" stroke="#94A3B8" fontSize={11} />
                  <YAxis stroke="#94A3B8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: '#151A26', borderColor: '#2A3142' }} />
                  <Legend />
                  <Bar dataKey="avg_score" name="Avg Score" fill="#38BDF8" />
                  <Bar dataKey="avg_moves" name="Avg Moves" fill="#A855F7" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* 3. Line Chart: Session Score & Moves Trend */}
          <div className="dungeon-panel rounded-2xl p-5">
            <h3 className="text-sm font-bold text-white">
              Session Performance Trend (Last 30 Sessions)
            </h3>
            <p className="mb-3 text-[11px] text-slate-400">
              Chronological trajectory of expedition scores and step counts.
            </p>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#2A3142" />
                  <XAxis dataKey="index" stroke="#94A3B8" fontSize={11} />
                  <YAxis stroke="#94A3B8" fontSize={11} />
                  <Tooltip contentStyle={{ backgroundColor: '#151A26', borderColor: '#2A3142' }} />
                  <Legend />
                  <Line type="monotone" dataKey="score" name="Score" stroke="#D4AF37" strokeWidth={2} />
                  <Line type="monotone" dataKey="moves" name="Moves" stroke="#10B981" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* 4. Pie Chart: Outcome Distribution */}
          <div className="dungeon-panel rounded-2xl p-5">
            <h3 className="text-sm font-bold text-white">
              Expedition Outcome Distribution
            </h3>
            <p className="mb-3 text-[11px] text-slate-400">
              Breakdown of victories vs. pit falls, Wumpus encounters, and retreats.
            </p>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={outcomes}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={85}
                    label
                  >
                    {outcomes.map((_, idx) => (
                      <Cell
                        key={idx}
                        fill={PIE_COLORS[idx % PIE_COLORS.length]}
                      />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: '#151A26', borderColor: '#2A3142' }} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* 5. Exploration Heatmap */}
          <div className="dungeon-panel rounded-2xl p-5 lg:col-span-2">
            <div className="mb-3 flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-white">
                  Dungeon Exploration Heatmap ({heatmap.grid_size}×{heatmap.grid_size})
                </h3>
                <p className="text-[11px] text-slate-400">
                  Cell visit density aggregated from recorded decision steps (max visits: {heatmap.max_visits}).
                </p>
              </div>
            </div>

            <div
              className={`mx-auto grid max-w-md gap-2 ${
                heatmap.grid_size === 8
                  ? 'grid-cols-8'
                  : heatmap.grid_size === 6
                  ? 'grid-cols-6'
                  : 'grid-cols-4'
              }`}
            >
              {heatmap.cells.map((cell) => (
                <div
                  key={`${cell.x},${cell.y}`}
                  className="flex aspect-square flex-col items-center justify-center rounded-xl border border-dungeon-stone text-xs"
                  style={{
                    backgroundColor: `rgba(212, 175, 55, ${0.08 + cell.intensity * 0.72})`,
                  }}
                >
                  <span className="font-mono text-[10px] text-slate-300">
                    {cell.x},{cell.y}
                  </span>
                  <span className="font-bold text-white">{cell.visits}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
