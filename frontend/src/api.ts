export interface HealthResponse {
  status: string;
  version: string;
  documents_dir: string;
  documents_dir_exists: boolean;
}

export interface FilterFileInfo {
  name: string;
  size_bytes: number;
  modified_at: string;
}

async function getJson<ResponseBody>(path: string): Promise<ResponseBody> {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`${path} failed: ${String(response.status)}`);
  }
  return (await response.json()) as ResponseBody;
}

export const fetchHealth = (): Promise<HealthResponse> => getJson<HealthResponse>('/api/health');
export const fetchFilters = (): Promise<FilterFileInfo[]> => getJson<FilterFileInfo[]>('/api/filters');
