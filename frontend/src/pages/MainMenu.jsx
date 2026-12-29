import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Compass,
  BrainCircuit,
  FlaskConical,
  BarChart3,
  History,
  Settings,
  Play,
  BookOpen,
  Flame,
} from 'lucide-react';
import { getActiveGame } from '../services/api';
import HowToPlayModal from '../components/modals/HowToPlayModal';

const MENU_CARDS = [
  {
    to: '/play',
    title: 'Manual Exploration',
    description:
      'Enter the cave with keyboard controls, torchlight, and environmental percepts.',
    icon: Compass,
    accent: 'text-dungeon-gold',
  },
  {
    to: '/ai',
    title: 'Autonomous AI Mode',
    description:
      'Watch the Knowledge-Based Agent perceive, deduce hazards, and navigate live.',
    icon: BrainCircuit,
    accent: 'text-dungeon-emerald',
  },
  {
    to: '/lab',
    title: 'Algorithm Laboratory',
    description:
      'Compare BFS, DFS, A*, Greedy Best-First Search, and KB Agent on identical seeds.',
    icon: FlaskConical,
    accent: 'text-sky-400',
  },
  {
    to: '/analytics',
    title: 'AI Analytics Dashboard',
    description:
      'Inspect win rates, survival metrics, exploration heatmaps, and Recharts comparisons.',
    icon: BarChart3,
    accent: 'text-purple-400',
  },
  {
    to: '/history',
    title: 'Game History & Replay',
    description:
      'Review past expeditions and step through recorded AI decision timelines.',
    icon: History,
    accent: 'text-amber-400',
  },
  {
    to: '/settings',
    title: 'Lab Settings',
    description:
      'Configure grid dimensions, difficulty, sound effects, and simulation speed.',
    icon: Settings,
    accent: 'text-slate-300',
  },
];

export default function MainMenu() {
  const navigate = useNavigate();
  const [activeSession, setActiveSession] = useState(null);
  const [howToOpen, setHowToOpen] = useState(false);

  useEffect(() => {
    let active = true;
    getActiveGame()
      .then((res) => {
        if (active && res?.active_session) {
          setActiveSession(res.active_session);
        }
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-8">
      <motion.section
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
        className="dungeon-panel relative overflow-hidden rounded-2xl p-8 shadow-torch"
      >
        <div className="pointer-events-none absolute -right-16 -top-16 h-64 w-64 rounded-full bg-dungeon-gold/10 blur-3xl" />

        <div className="relative flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full border border-dungeon-gold/40 bg-dungeon-gold/10 px-3 py-1 text-xs font-semibold text-dungeon-gold">
              <Flame className="h-3.5 w-3.5 animate-pulse" />
              BCS515B Artificial Intelligence Lab
            </span>
            <h1 className="mt-3 text-3xl font-bold tracking-tight text-white md:text-4xl">
              Wumpus World AI Lab
            </h1>
            <p className="mt-2 max-w-2xl text-sm text-slate-300">
              An intelligent dungeon exploration simulation combining classical
              propositional reasoning, heuristic search, and dark-fantasy tactical gameplay.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Link
              to="/play"
              className="inline-flex items-center gap-2 rounded-xl bg-dungeon-gold px-5 py-3 text-sm font-semibold text-dungeon-charcoal transition hover:brightness-110"
            >
              <Compass className="h-4 w-4" />
              New Expedition
            </Link>

            {activeSession && (
              <button
                type="button"
                onClick={() =>
                  navigate(`/play?session=${activeSession.session_id}`)
                }
                className="inline-flex items-center gap-2 rounded-xl border border-dungeon-emerald/50 bg-dungeon-emerald/15 px-4 py-3 text-sm font-semibold text-dungeon-emerald transition hover:bg-dungeon-emerald/25"
              >
                <Play className="h-4 w-4" />
                Continue Game ({activeSession.state.grid_size}×
                {activeSession.state.grid_size})
              </button>
            )}

            <button
              type="button"
              onClick={() => setHowToOpen(true)}
              className="inline-flex items-center gap-2 rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-4 py-3 text-sm font-medium text-slate-200 transition hover:border-dungeon-gold/40 hover:text-dungeon-gold"
            >
              <BookOpen className="h-4 w-4" />
              How to Play
            </button>
          </div>
        </div>
      </motion.section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {MENU_CARDS.map((card, index) => {
          const Icon = card.icon;
          return (
            <motion.div
              key={card.to}
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35, delay: index * 0.05 }}
            >
              <Link
                to={card.to}
                className="dungeon-panel group flex h-full flex-col justify-between rounded-xl p-5 transition hover:border-dungeon-gold/50 hover:shadow-torch"
              >
                <div>
                  <Icon className={`h-7 w-7 ${card.accent}`} />
                  <h2 className="mt-4 text-lg font-semibold text-white group-hover:text-dungeon-gold">
                    {card.title}
                  </h2>
                  <p className="mt-1.5 text-sm text-slate-400">
                    {card.description}
                  </p>
                </div>
                <span className="mt-4 text-xs font-medium text-dungeon-gold/80 group-hover:text-dungeon-gold">
                  Open Module →
                </span>
              </Link>
            </motion.div>
          );
        })}
      </section>

      <HowToPlayModal open={howToOpen} onClose={() => setHowToOpen(false)} />
    </div>
  );
}
