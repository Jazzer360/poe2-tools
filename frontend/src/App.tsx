import { FileText, FolderX } from 'lucide-react';
import { useEffect, useState } from 'react';
import { fetchFilters, fetchHealth, type FilterFileInfo, type HealthResponse } from './api.ts';

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [filters, setFilters] = useState<FilterFileInfo[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([fetchHealth(), fetchFilters()])
      .then(([healthResult, filterResult]) => {
        setHealth(healthResult);
        setFilters(filterResult);
      })
      .catch((caught: unknown) => {
        setError(caught instanceof Error ? caught.message : String(caught));
      });
  }, []);

  return (
    <main>
      <h1>PoE2 Tools</h1>
      {error !== null && <p role="alert">Backend unreachable: {error}</p>}
      {health !== null && (
        <p>
          Game folder: <code>{health.documents_dir}</code>
          {!health.documents_dir_exists && (
            <span className="warning">
              <FolderX size={16} aria-hidden /> not found (set POE2_DOCUMENTS_DIR)
            </span>
          )}
        </p>
      )}
      <h2>Item filters</h2>
      <ul>
        {filters.map((filterFile) => (
          <li key={filterFile.name}>
            <FileText size={16} aria-hidden /> {filterFile.name}
          </li>
        ))}
      </ul>
    </main>
  );
}
