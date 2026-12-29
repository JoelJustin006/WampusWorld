import { BrainCircuit, CheckCircle2, AlertTriangle, MessageSquareText } from 'lucide-react';

export default function KBInspector({ knowledgeMap, activeDecision }) {
  const safeCount = knowledgeMap?.safe_cells?.length ?? 0;
  const visitedCount = knowledgeMap?.visited?.length ?? 0;
  const confirmedPits = knowledgeMap?.confirmed_pits || [];
  const confirmedWumpus = knowledgeMap?.confirmed_wumpus;
  const possiblePits = knowledgeMap?.possible_pits || [];
  const possibleWumpus = knowledgeMap?.possible_wumpus || [];
  const breezeClauses = knowledgeMap?.breeze_clauses || {};
  const stenchClauses = knowledgeMap?.stench_clauses || {};

  return (
    <div className="space-y-4">
      {/* Knowledge Base Summary */}
      <div className="dungeon-panel rounded-2xl p-4">
        <div className="flex items-center gap-2">
          <BrainCircuit className="h-4 w-4 text-dungeon-emerald" />
          <h3 className="text-sm font-bold text-white">
            Propositional Knowledge Base
          </h3>
        </div>

        <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
          <div className="rounded-xl border border-dungeon-stone/70 bg-dungeon-charcoal/80 p-2.5">
            <span className="text-slate-400">Visited Cells</span>
            <p className="mt-0.5 text-base font-bold text-dungeon-emerald">
              {visitedCount}
            </p>
          </div>
          <div className="rounded-xl border border-dungeon-stone/70 bg-dungeon-charcoal/80 p-2.5">
            <span className="text-slate-400">Proven Safe</span>
            <p className="mt-0.5 text-base font-bold text-teal-300">
              {safeCount}
            </p>
          </div>
        </div>

        <div className="mt-3 space-y-1.5 text-xs">
          <p className="text-slate-300">
            <strong className="text-red-300">Confirmed Pits:</strong>{' '}
            {confirmedPits.length
              ? confirmedPits.map(([x, y]) => `(${x},${y})`).join(', ')
              : 'None'}
          </p>
          <p className="text-slate-300">
            <strong className="text-red-300">Confirmed Wumpus:</strong>{' '}
            {knowledgeMap?.wumpus_dead
              ? 'Slain'
              : confirmedWumpus
              ? `(${confirmedWumpus[0]},${confirmedWumpus[1]})`
              : 'Unknown'}
          </p>
        </div>
      </div>

      {/* Inferred & Uncertain Facts */}
      <div className="dungeon-panel space-y-3 rounded-2xl p-4 text-xs">
        <div>
          <p className="flex items-center gap-1.5 font-semibold text-dungeon-emerald">
            <CheckCircle2 className="h-3.5 w-3.5" /> Inferred Facts (Step{' '}
            {activeDecision?.step_number ?? 0})
          </p>
          {activeDecision?.logical_conclusions?.length ? (
            <ul className="mt-1.5 list-disc space-y-1 pl-4 text-slate-300">
              {activeDecision.logical_conclusions.map((c, idx) => (
                <li key={idx}>{c}</li>
              ))}
            </ul>
          ) : (
            <p className="mt-1 text-slate-500">
              No new deductions in this step.
            </p>
          )}
        </div>

        <div className="border-t border-dungeon-stone/60 pt-3">
          <p className="flex items-center gap-1.5 font-semibold text-amber-300">
            <AlertTriangle className="h-3.5 w-3.5" /> Uncertain Facts & Clauses
          </p>
          <p className="mt-1 text-slate-300">
            Possible Pits:{' '}
            {possiblePits.length
              ? possiblePits.map(([x, y]) => `(${x},${y})`).join(', ')
              : 'None'}
          </p>
          <p className="mt-0.5 text-slate-300">
            Possible Wumpus:{' '}
            {possibleWumpus.length
              ? possibleWumpus.map(([x, y]) => `(${x},${y})`).join(', ')
              : 'None'}
          </p>
          {Object.entries(breezeClauses).map(([src, cands]) => (
            <p key={`b-${src}`} className="mt-1 font-mono text-[11px] text-sky-300">
              Breeze({src}) ⇒ Pit ∈ {JSON.stringify(cands)}
            </p>
          ))}
          {Object.entries(stenchClauses).map(([src, cands]) => (
            <p key={`s-${src}`} className="mt-1 font-mono text-[11px] text-red-300">
              Stench({src}) ⇒ Wumpus ∈ {JSON.stringify(cands)}
            </p>
          ))}
        </div>
      </div>

      {/* Reasoning Explanation */}
      <div className="dungeon-panel rounded-2xl p-4 text-xs">
        <p className="flex items-center gap-1.5 font-semibold text-dungeon-gold">
          <MessageSquareText className="h-3.5 w-3.5" /> Reasoning Explanation
        </p>
        <p className="mt-2 leading-relaxed text-slate-200">
          {activeDecision?.explanation ||
            'Start or step the autonomous agent to observe real-time logical reasoning.'}
        </p>
      </div>
    </div>
  );
}
