import { Clock, Wind, Skull, Sparkles } from 'lucide-react';

export default function DecisionTimeline({
  decisions = [],
  selectedIndex = null,
  onSelectStep,
}) {
  return (
    <div className="dungeon-panel flex h-[620px] flex-col rounded-2xl p-4">
      <div className="mb-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Clock className="h-4 w-4 text-dungeon-gold" />
          <h3 className="text-sm font-bold text-white">Decision Timeline</h3>
        </div>
        <span className="text-[11px] text-slate-400">
          {decisions.length} steps
        </span>
      </div>

      {decisions.length === 0 ? (
        <div className="flex flex-1 items-center justify-center text-center text-xs text-slate-500">
          Click Step or Play to record AI perception, inference, and action events.
        </div>
      ) : (
        <div className="flex-1 space-y-2.5 overflow-y-auto pr-1">
          {decisions.map((item, idx) => {
            const isSelected = selectedIndex === idx;
            const p = item.percepts || {};
            return (
              <button
                key={item.step_number}
                type="button"
                onClick={() => onSelectStep(idx)}
                data-testid={`timeline-step-${item.step_number}`}
                className={`w-full rounded-xl border p-3 text-left text-xs transition ${
                  isSelected
                    ? 'border-dungeon-gold bg-dungeon-gold/10 shadow-torch'
                    : 'border-dungeon-stone/70 bg-dungeon-charcoal/80 hover:border-slate-500'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-white">
                    Step #{item.step_number} • ({item.position[0]},{item.position[1]}){' '}
                    {item.facing}
                  </span>
                  <span className="rounded bg-dungeon-navy px-2 py-0.5 font-mono text-[10px] font-semibold text-dungeon-gold">
                    {item.chosen_action}
                  </span>
                </div>

                {/* Percepts */}
                <div className="mt-1.5 flex flex-wrap gap-1.5 text-[10px]">
                  {p.breeze && (
                    <span className="inline-flex items-center gap-0.5 rounded bg-sky-500/20 px-1.5 py-0.5 text-sky-300">
                      <Wind className="h-2.5 w-2.5" /> Breeze
                    </span>
                  )}
                  {p.stench && (
                    <span className="inline-flex items-center gap-0.5 rounded bg-dungeon-danger/20 px-1.5 py-0.5 text-red-300">
                      <Skull className="h-2.5 w-2.5" /> Stench
                    </span>
                  )}
                  {p.glitter && (
                    <span className="inline-flex items-center gap-0.5 rounded bg-dungeon-gold/20 px-1.5 py-0.5 text-dungeon-gold">
                      <Sparkles className="h-2.5 w-2.5" /> Glitter
                    </span>
                  )}
                  {!p.breeze && !p.stench && !p.glitter && (
                    <span className="text-slate-500">Clear percepts</span>
                  )}
                </div>

                {/* KB Updates & Candidates */}
                {item.kb_updates?.length > 0 && (
                  <p className="mt-1.5 text-[11px] text-dungeon-emerald">
                    KB: {item.kb_updates[0]}
                  </p>
                )}
                {item.candidate_actions?.length > 0 && (
                  <p className="mt-1 text-[11px] text-slate-400">
                    Candidates: {item.candidate_actions.join(' | ')}
                  </p>
                )}
                <p className="mt-1 line-clamp-2 text-[11px] text-slate-300">
                  {item.explanation}
                </p>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
