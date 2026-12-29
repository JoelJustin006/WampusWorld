import { useEffect, useState } from 'react';
import Navbar from './Navbar';
import { checkHealth } from '../../services/api';

export default function DungeonShell({ children }) {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    let active = true;

    async function verifyBackend() {
      try {
        const data = await checkHealth();
        if (active) setHealth(data);
      } catch {
        if (active) setHealth({ status: 'offline' });
      }
    }

    verifyBackend();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="min-h-screen bg-dungeon-charcoal text-slate-100">
      <Navbar health={health} />
      <main className="mx-auto max-w-7xl px-4 py-8">{children}</main>
    </div>
  );
}
