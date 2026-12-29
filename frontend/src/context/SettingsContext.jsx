import { createContext, useContext, useEffect, useState } from 'react';
import { getSettings, updateSettings as apiUpdateSettings } from '../services/api';

const DEFAULT_SETTINGS = {
  sound_enabled: true,
  sound_volume: 0.6,
  default_grid_size: 4,
  default_difficulty: 'normal',
  simulation_speed_ms: 500,
  show_fog_of_war: true,
  show_torchlight: true,
};

const SettingsContext = createContext({
  settings: DEFAULT_SETTINGS,
  loading: false,
  saveSettings: async () => {},
});

export function SettingsProvider({ children }) {
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    getSettings()
      .then((data) => {
        if (active && data) setSettings(data);
      })
      .catch(() => {})
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  async function saveSettings(patch) {
    const merged = { ...settings, ...patch };
    setSettings(merged);
    try {
      const saved = await apiUpdateSettings(merged);
      setSettings(saved);
      return saved;
    } catch {
      return merged;
    }
  }

  return (
    <SettingsContext.Provider value={{ settings, loading, saveSettings }}>
      {children}
    </SettingsContext.Provider>
  );
}

export function useSettings() {
  return useContext(SettingsContext);
}
