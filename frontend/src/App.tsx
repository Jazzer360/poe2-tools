import { FolderX } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, type HealthResponse } from './api.ts';
import { FilterPage } from './filters/FilterPage.tsx';

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .health()
      .then(setHealth)
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : String(caught));
      });
  }, []);

  return (
    <main>
      <header className="app-header">
        <h1>PoE2 Tools</h1>
        {health !== null && (
          <span className="muted">
            Game folder <code>{health.documents_dir}</code>
            {!health.documents_dir_exists && (
              <span className="warning">
                <FolderX size={16} aria-hidden /> not found — set POE2_DOCUMENTS_DIR
              </span>
            )}
          </span>
        )}
      </header>
      {error !== null && <p role="alert">Backend unreachable: {error}</p>}
      <FilterPage />
    </main>
  );
}
