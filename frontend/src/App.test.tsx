import { render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import App from './App.tsx';

afterEach(() => {
  vi.unstubAllGlobals();
});

test('lists filters returned by the backend', async () => {
  const responses: Record<string, unknown> = {
    '/api/health': { status: 'ok', version: '0.1.0', documents_dir: 'C:/poe2', documents_dir_exists: true },
    '/api/filters': [{ name: 'NeverSink.filter', size_bytes: 10, modified_at: '2026-12-12T00:00:00Z' }],
  };
  vi.stubGlobal('fetch', (path: string) =>
    Promise.resolve(new Response(JSON.stringify(responses[path]), { status: 200 })),
  );
  render(<App />);
  expect(await screen.findByText('NeverSink.filter')).toBeInTheDocument();
});
