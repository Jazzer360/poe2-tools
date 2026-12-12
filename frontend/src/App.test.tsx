import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import App from './App.tsx';

afterEach(() => {
  vi.unstubAllGlobals();
});

const goldTier = {
  key: 'gold/any',
  type_path: 'gold',
  tier: 'any',
  section: '[0100] Gold',
  visibility: 'Show',
  base_visibility: 'Show',
  conditions: ['BaseType == "Gold"'],
  actions: { SetFontSize: '40' },
  is_continue: false,
  overridden: false,
};

function stubBackend(calls: { method: string; path: string; body: unknown }[]): void {
  const responses: Record<string, unknown> = {
    '/api/health': {
      status: 'ok',
      version: '0.1.0',
      documents_dir: 'C:/poe2',
      documents_dir_exists: true,
      data_dir: 'C:/data',
    },
    '/api/filter-project': {
      project: {
        output_name: 'PoE2Tools',
        strictness: '1-REGULAR',
        style: 'DEFAULT',
        overrides: { overrides: [] },
      },
      base: { downloaded: true, version: '1.0.0a' },
      strictness_levels: ['1-REGULAR', '3-STRICT'],
      base_styles: ['DEFAULT'],
    },
    '/api/filter-project/tiers': [goldTier],
    '/api/filter-project/overrides': { overrides: { overrides: [] } },
  };
  vi.stubGlobal('fetch', (path: string, init?: RequestInit) => {
    const method = init?.method ?? 'GET';
    const body: unknown = typeof init?.body === 'string' ? JSON.parse(init.body) : undefined;
    calls.push({ method, path, body });
    return Promise.resolve(new Response(JSON.stringify(responses[path]), { status: 200 }));
  });
}

test('shows tiers with a preview label from the base filter', async () => {
  stubBackend([]);
  render(<App />);
  expect(await screen.findByText('Gold')).toBeInTheDocument();
  expect(screen.getByText('gold/any')).toBeInTheDocument();
  expect(screen.getByText('NeverSink 1.0.0a')).toBeInTheDocument();
});

test('hide button saves a Hide override', async () => {
  const calls: { method: string; path: string; body: unknown }[] = [];
  stubBackend(calls);
  render(<App />);
  fireEvent.click(await screen.findByLabelText('Hide gold/any'));
  await vi.waitFor(() => {
    expect(calls).toContainEqual({
      method: 'PUT',
      path: '/api/filter-project/overrides',
      body: { key: 'gold/any', visibility: 'Hide', style: {} },
    });
  });
});
