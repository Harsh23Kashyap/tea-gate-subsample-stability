// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; label: string; evidence: string[]; display_values: string[] }

export interface Draw {
  draw: number;
  kept: number;
  removed: number[];
  p_min: number;
  passes: boolean;
  selection_flip: boolean;
  gated_conclusion_flip: boolean;
  rank_conclusion_flip: boolean;
}

export interface Dataset {
  key: string;
  label: string;
  file: string;
  outcome: string;
  group: string;
  parametric_test: string;
  rank_test: string;
  rows: number;
  source: { file: string; sha256: string };
  full_gate: { passes: boolean; p_min: number; margin: number; checks: Record<string, number> };
  selection_flips: number;
  class: string;
  draws: Draw[];
}

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  run: { draws_per_dataset: number; fraction: number; alpha: number; summary: { file: string; sha256: string } };
  datasets: Dataset[];
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.datasets) || data.datasets.some((d) => !Array.isArray(d.draws))) {
    throw new Error("unexpected data shape");
  }
  return data;
}
