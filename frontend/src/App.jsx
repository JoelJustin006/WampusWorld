import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { SettingsProvider } from './context/SettingsContext';
import DungeonShell from './components/layout/DungeonShell';
import MainMenu from './pages/MainMenu';
import ManualGamePage from './pages/ManualGamePage';
import AutonomousAIPage from './pages/AutonomousAIPage';
import AlgorithmLabPage from './pages/AlgorithmLabPage';
import AnalyticsPage from './pages/AnalyticsPage';
import HistoryReplayPage from './pages/HistoryReplayPage';
import SettingsPage from './pages/SettingsPage';

export default function App() {
  return (
    <SettingsProvider>
      <BrowserRouter>
        <DungeonShell>
          <Routes>
            <Route path="/" element={<MainMenu />} />
            <Route path="/play" element={<ManualGamePage />} />
            <Route path="/ai" element={<AutonomousAIPage />} />
            <Route path="/lab" element={<AlgorithmLabPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/history" element={<HistoryReplayPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </DungeonShell>
      </BrowserRouter>
    </SettingsProvider>
  );
}
