import type { components } from './api-schema.ts';

type Schemas = components['schemas'];
export type HealthResponse = Schemas['HealthResponse'];
export type FilterFileInfo = Schemas['FilterFileInfo'];
export type FilterProject = Schemas['FilterProject'];
export type FilterProjectState = Schemas['FilterProjectState'];
export type BaseStatus = Schemas['BaseStatus'];
export type TierView = Schemas['TierView'];
export type TierOverride = Schemas['TierOverride'];
export type TierStyle = Schemas['TierStyle'];
export type Color = Schemas['Color'];
export type WriteResult = Schemas['WriteResult'];
export type Visibility = TierView['visibility'];

async function request<ResponseBody>(path: string, init: RequestInit = {}): Promise<ResponseBody> {
  const headers: HeadersInit = init.body === undefined ? {} : { 'Content-Type': 'application/json' };
  const response = await fetch(path, { ...init, headers });
  if (!response.ok) {
    throw new Error(`${path} failed (${String(response.status)}): ${await response.text()}`);
  }
  return (await response.json()) as ResponseBody;
}

const jsonBody = (value: unknown): string => JSON.stringify(value);

export const api = {
  health: () => request<HealthResponse>('/api/health'),
  filterFiles: () => request<FilterFileInfo[]>('/api/filters'),
  filterProject: () => request<FilterProjectState>('/api/filter-project'),
  saveFilterProject: (project: FilterProject) =>
    request<FilterProjectState>('/api/filter-project', { method: 'PUT', body: jsonBody(project) }),
  refreshBase: () => request<BaseStatus>('/api/filter-project/refresh-base', { method: 'POST' }),
  tiers: () => request<TierView[]>('/api/filter-project/tiers'),
  setOverride: (override: TierOverride) =>
    request<FilterProject>('/api/filter-project/overrides', { method: 'PUT', body: jsonBody(override) }),
  clearOverride: (key: string) =>
    request<FilterProject>(`/api/filter-project/overrides?key=${encodeURIComponent(key)}`, {
      method: 'DELETE',
    }),
  writeFilter: () => request<WriteResult>('/api/filter-project/write', { method: 'POST' }),
};
