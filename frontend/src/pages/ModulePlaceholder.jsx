export default function ModulePlaceholder({ title, phase, description }) {
  return (
    <div className="dungeon-panel rounded-2xl p-8">
      <span className="rounded-full border border-dungeon-gold/30 bg-dungeon-gold/10 px-3 py-1 text-xs font-semibold text-dungeon-gold">
        {phase}
      </span>
      <h1 className="mt-4 text-2xl font-bold text-white">{title}</h1>
      <p className="mt-2 max-w-2xl text-sm text-slate-400">{description}</p>
    </div>
  );
}
