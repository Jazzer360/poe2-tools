import { Download, Eye, EyeOff, RefreshCw, RotateCcw, Search, SlidersHorizontal } from 'lucide-react';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { api, type FilterProjectState, type TierOverride, type TierView, type WriteResult } from '../api.ts';
import { TierEditor } from './TierEditor.tsx';
import { TierLabel } from './TierLabel.tsx';

const ALL_SECTIONS = '';

function describeError(caught: unknown): string {
  return caught instanceof Error ? caught.message : String(caught);
}

export function FilterPage() {
  const [state, setState] = useState<FilterProjectState | null>(null);
  const [tiers, setTiers] = useState<TierView[]>([]);
  const [search, setSearch] = useState('');
  const [section, setSection] = useState(ALL_SECTIONS);
  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastWrite, setLastWrite] = useState<WriteResult | null>(null);

  const run = useCallback(async (action: () => Promise<void>) => {
    setBusy(true);
    setError(null);
    try {
      await action();
    } catch (caught: unknown) {
      setError(describeError(caught));
    } finally {
      setBusy(false);
    }
  }, []);

  const reload = useCallback(async () => {
    const [projectState, tierList] = await Promise.all([api.filterProject(), api.tiers()]);
    setState(projectState);
    setTiers(tierList);
  }, []);

  useEffect(() => {
    let cancelled = false;
    Promise.all([api.filterProject(), api.tiers()])
      .then(([projectState, tierList]) => {
        if (!cancelled) {
          setState(projectState);
          setTiers(tierList);
        }
      })
      .catch((caught: unknown) => {
        if (!cancelled) {
          setError(describeError(caught));
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const sections = useMemo(() => {
    const counts = new Map<string, number>();
    for (const tier of tiers) {
      const name = tier.section ?? 'Other';
      counts.set(name, (counts.get(name) ?? 0) + 1);
    }
    return [...counts.entries()];
  }, [tiers]);

  const visibleTiers = useMemo(() => {
    const needle = search.trim().toLowerCase();
    return tiers.filter((tier) => {
      if (section !== ALL_SECTIONS && (tier.section ?? 'Other') !== section) {
        return false;
      }
      if (needle === '') {
        return true;
      }
      return [tier.key, ...tier.conditions].join(' ').toLowerCase().includes(needle);
    });
  }, [tiers, search, section]);

  const overridesByKey = useMemo(
    () => new Map((state?.project.overrides?.overrides ?? []).map((override) => [override.key, override])),
    [state],
  );
  const selectedTier = tiers.find((tier) => tier.key === selectedKey);

  const saveOverride = (override: TierOverride) =>
    run(async () => {
      await api.setOverride(override);
      await reload();
    });

  const toggleVisibility = (tier: TierView) => {
    const existing = overridesByKey.get(tier.key);
    const target = tier.visibility === 'Hide' ? 'Show' : 'Hide';
    const visibility = target === tier.base_visibility ? null : target;
    const style = existing?.style ?? {};
    if (visibility === null && Object.keys(style).length === 0) {
      void run(async () => {
        await api.clearOverride(tier.key);
        await reload();
      });
      return;
    }
    void saveOverride({ key: tier.key, visibility, style });
  };

  if (state === null) {
    return <p>{error ?? 'Loading filter (first run downloads NeverSink’s filter)…'}</p>;
  }

  const project = state.project;
  return (
    <section className="filter-page">
      <div className="toolbar">
        <label>
          Strictness{' '}
          <select
            value={project.strictness}
            disabled={busy}
            onChange={(event) => {
              const strictness = state.strictness_levels.find((level) => level === event.target.value);
              if (strictness !== undefined) {
                void run(async () => {
                  await api.saveFilterProject({ ...project, strictness });
                  await reload();
                });
              }
            }}
          >
            {state.strictness_levels.map((level) => (
              <option key={level}>{level}</option>
            ))}
          </select>
        </label>
        <label>
          Style{' '}
          <select
            value={project.style}
            disabled={busy}
            onChange={(event) => {
              const style = state.base_styles.find((candidate) => candidate === event.target.value);
              if (style !== undefined) {
                void run(async () => {
                  await api.saveFilterProject({ ...project, style });
                  await reload();
                });
              }
            }}
          >
            {state.base_styles.map((style) => (
              <option key={style}>{style}</option>
            ))}
          </select>
        </label>
        <span className="muted">NeverSink {state.base.version ?? 'not downloaded'}</span>
        <button
          type="button"
          disabled={busy}
          onClick={() =>
            void run(async () => {
              await api.refreshBase();
              await reload();
            })
          }
        >
          <RefreshCw size={16} aria-hidden /> Update base
        </button>
        <span className="spacer" />
        <span className="muted">{overridesByKey.size} overrides</span>
        <button
          type="button"
          className="primary"
          disabled={busy}
          onClick={() =>
            void run(async () => {
              setLastWrite(await api.writeFilter());
            })
          }
        >
          <Download size={16} aria-hidden /> Write {project.output_name}.filter
        </button>
      </div>

      {error !== null && <p role="alert">{error}</p>}
      {lastWrite !== null && (
        <div className="notice" role="status">
          Wrote <code>{lastWrite.path}</code>. {lastWrite.reload_hint}
          {lastWrite.report.unmatched_keys.length > 0 && (
            <p className="warning">
              Overrides no longer matching any tier (base filter changed?):{' '}
              {lastWrite.report.unmatched_keys.join(', ')}
            </p>
          )}
        </div>
      )}

      <div className="filter-layout">
        <nav className="sections" aria-label="Filter sections">
          <button
            type="button"
            className={section === ALL_SECTIONS ? 'active' : ''}
            onClick={() => {
              setSection(ALL_SECTIONS);
            }}
          >
            All ({tiers.length})
          </button>
          {sections.map(([name, count]) => (
            <button
              type="button"
              key={name}
              className={section === name ? 'active' : ''}
              onClick={() => {
                setSection(name);
              }}
            >
              {name} ({count})
            </button>
          ))}
        </nav>

        <div className="tiers">
          <label className="search">
            <Search size={16} aria-hidden />
            <input
              type="search"
              placeholder="Search tiers, classes, base types…"
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
              }}
            />
          </label>
          <ul className="tier-list">
            {visibleTiers.map((tier) => (
              <li key={tier.key} className={tier.key === selectedKey ? 'selected' : ''}>
                <TierLabel tier={tier} />
                <span className="tier-key" title={tier.conditions.join('\n')}>
                  {tier.key}
                  {tier.is_continue && <span className="badge">decorator</span>}
                  {tier.overridden && <span className="badge badge-override">override</span>}
                </span>
                <span className="tier-actions">
                  <button
                    type="button"
                    disabled={busy}
                    aria-label={tier.visibility === 'Hide' ? `Show ${tier.key}` : `Hide ${tier.key}`}
                    onClick={() => {
                      toggleVisibility(tier);
                    }}
                  >
                    {tier.visibility === 'Hide' ? (
                      <EyeOff size={16} aria-hidden />
                    ) : (
                      <Eye size={16} aria-hidden />
                    )}
                  </button>
                  <button
                    type="button"
                    aria-label={`Edit ${tier.key}`}
                    onClick={() => {
                      setSelectedKey(tier.key);
                    }}
                  >
                    <SlidersHorizontal size={16} aria-hidden />
                  </button>
                  {tier.overridden && (
                    <button
                      type="button"
                      disabled={busy}
                      aria-label={`Reset ${tier.key}`}
                      onClick={() =>
                        void run(async () => {
                          await api.clearOverride(tier.key);
                          await reload();
                        })
                      }
                    >
                      <RotateCcw size={16} aria-hidden />
                    </button>
                  )}
                </span>
              </li>
            ))}
          </ul>
        </div>

        {selectedTier !== undefined && (
          <TierEditor
            key={selectedTier.key}
            tier={selectedTier}
            existing={overridesByKey.get(selectedTier.key)}
            onSave={(override) => void saveOverride(override)}
            onClose={() => {
              setSelectedKey(null);
            }}
          />
        )}
      </div>
    </section>
  );
}
