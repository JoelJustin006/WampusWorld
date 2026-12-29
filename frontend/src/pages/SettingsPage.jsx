import { useState } from 'react';
import { Settings as SettingsIcon, Save, Check } from 'lucide-react';
import { useSettings } from '../context/SettingsContext';

export default function SettingsPage() {
  const { settings, saveSettings } = useSettings();
  const [form, setForm] = useState(settings);
  const [savedBanner, setSavedBanner] = useState(false);

  async function handleSave(e) {
    e.preventDefault();
    const updated = await saveSettings(form);
    setForm(updated);
    setSavedBanner(true);
    setTimeout(() => setSavedBanner(false), 2000);
  }

  return (
    <form onSubmit={handleSave} className="mx-auto max-w-2xl space-y-6">
      <div className="dungeon-panel rounded-2xl p-6 sm:p-8">
        <div className="flex items-center gap-3">
          <SettingsIcon className="h-6 w-6 text-dungeon-gold" />
          <div>
            <h1 className="text-2xl font-bold text-white">Lab Settings</h1>
            <p className="text-xs text-slate-400">
              Preferences are persisted in SQLite via /api/settings.
            </p>
          </div>
        </div>

        <div className="mt-6 space-y-5 text-sm">
          <div className="flex items-center justify-between rounded-xl border border-dungeon-stone bg-dungeon-charcoal/70 p-4">
            <div>
              <p className="font-medium text-white">Dungeon Sound Effects</p>
              <p className="text-xs text-slate-400">Synthesized Web Audio SFX</p>
            </div>
            <input
              type="checkbox"
              checked={form.sound_enabled}
              onChange={(e) => setForm({ ...form, sound_enabled: e.target.checked })}
              className="h-4 w-4 accent-dungeon-gold"
            />
          </div>

          <div className="flex items-center justify-between rounded-xl border border-dungeon-stone bg-dungeon-charcoal/70 p-4">
            <div>
              <p className="font-medium text-white">Fog of War</p>
              <p className="text-xs text-slate-400">Hide unexplored tiles until visited</p>
            </div>
            <input
              type="checkbox"
              checked={form.show_fog_of_war}
              onChange={(e) => setForm({ ...form, show_fog_of_war: e.target.checked })}
              className="h-4 w-4 accent-dungeon-gold"
            />
          </div>

          <div className="flex items-center justify-between rounded-xl border border-dungeon-stone bg-dungeon-charcoal/70 p-4">
            <div>
              <p className="font-medium text-white">Torchlight Glow</p>
              <p className="text-xs text-slate-400">Warm ambient light around explorer</p>
            </div>
            <input
              type="checkbox"
              checked={form.show_torchlight}
              onChange={(e) => setForm({ ...form, show_torchlight: e.target.checked })}
              className="h-4 w-4 accent-dungeon-gold"
            />
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="text-xs font-semibold uppercase text-slate-400">
                Default Grid Size
              </label>
              <select
                value={form.default_grid_size}
                onChange={(e) =>
                  setForm({ ...form, default_grid_size: Number(e.target.value) })
                }
                className="mt-1.5 w-full rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2.5 text-white"
              >
                <option value={4}>4 × 4</option>
                <option value={6}>6 × 6</option>
                <option value={8}>8 × 8</option>
              </select>
            </div>

            <div>
              <label className="text-xs font-semibold uppercase text-slate-400">
                Default Difficulty
              </label>
              <select
                value={form.default_difficulty}
                onChange={(e) =>
                  setForm({ ...form, default_difficulty: e.target.value })
                }
                className="mt-1.5 w-full rounded-xl border border-dungeon-stone bg-dungeon-charcoal px-3 py-2.5 text-white"
              >
                <option value="easy">Easy</option>
                <option value="normal">Normal</option>
                <option value="hard">Hard</option>
              </select>
            </div>
          </div>
        </div>

        <div className="mt-6 flex items-center justify-between">
          {savedBanner ? (
            <span className="inline-flex items-center gap-1.5 text-xs font-medium text-dungeon-emerald">
              <Check className="h-4 w-4" /> Settings saved
            </span>
          ) : (
            <span />
          )}
          <button
            type="submit"
            className="inline-flex items-center gap-2 rounded-xl bg-dungeon-gold px-5 py-2.5 text-sm font-semibold text-dungeon-charcoal hover:brightness-110"
          >
            <Save className="h-4 w-4" />
            Save Settings
          </button>
        </div>
      </div>
    </form>
  );
}
