import type {
  AlgorithmInfo,
  BufferConfig,
  BufferInfo,
  Catalog,
  HeuristicConfig,
  HeuristicInfo,
  ReplayConfig,
  StreamOptions,
} from "../api/streaming";

/** The run configuration the user edits before starting a replay. */
export type Draft = {
  algorithm: string;
  params: Record<string, unknown>;
  buffers: Record<string, BufferConfig>;
  stream: StreamOptions;
  speed: number;
  trackBuffers: boolean;
};

export const SPEEDS = [
  { value: "20", label: "20/s" },
  { value: "200", label: "200/s" },
  { value: "2000", label: "2k/s" },
  { value: "20000", label: "20k/s" },
  { value: "0", label: "Max" },
];

export function findAlgorithm(catalog: Catalog, key: string): AlgorithmInfo | undefined {
  return catalog.algorithms.find((algorithm) => algorithm.key === key);
}

export function findHeuristic(catalog: Catalog, name: string): HeuristicInfo | undefined {
  return catalog.heuristics.find((heuristic) => heuristic.name === name);
}

/** The draft for an algorithm with default capacities and FIFO everywhere. */
export function defaultDraft(algorithm: AlgorithmInfo, previous?: Partial<Draft>): Draft {
  return {
    algorithm: algorithm.key,
    params: { ...algorithm.default_params },
    buffers: Object.fromEntries(
      algorithm.buffers.map((buffer) => [
        buffer.name,
        { capacity: buffer.default_capacity, heuristic: { name: "fifo", params: {} } },
      ]),
    ),
    stream: algorithm.stream,
    speed: previous?.speed ?? 200,
    trackBuffers: previous?.trackBuffers ?? true,
  };
}

/** The parameters of a heuristic, completed with its defaults. */
export function heuristicParams(info: HeuristicInfo | undefined, params: Record<string, unknown> | undefined) {
  return { ...(info?.default_params ?? {}), ...(params ?? {}) };
}

/**
 * The memory of a buffer in entries: its capacity plus the capacities of the private buffers of
 * its heuristic, recursively (paper: the sum of all capacities).
 */
export function bufferMemory(catalog: Catalog, capacity: number, heuristicName: string, params?: Record<string, unknown>): number {
  const info = findHeuristic(catalog, heuristicName);
  if (!info) return capacity;
  const values = heuristicParams(info, params);
  let total = capacity;
  for (const privateBuffer of info.private_buffers) {
    const privateCapacity = privateBuffer.capacity === "c" ? capacity : Number(values[privateBuffer.capacity] ?? 0);
    total += privateBuffer.heuristic
      ? bufferMemory(catalog, privateCapacity, privateBuffer.heuristic)
      : privateCapacity;
  }
  return total;
}

export function draftMemory(catalog: Catalog, draft: Draft): number {
  return Object.values(draft.buffers).reduce(
    (sum, buffer) => sum + bufferMemory(catalog, buffer.capacity, buffer.heuristic?.name ?? "fifo", buffer.heuristic?.params),
    0,
  );
}

export function toReplayConfig(draft: Draft, ocelId: string, name?: string): ReplayConfig {
  return {
    ocel_id: ocelId,
    algorithm: draft.algorithm,
    name,
    params: draft.params,
    buffers: draft.buffers,
    stream: draft.stream,
    speed: draft.speed,
    track_buffers: draft.trackBuffers,
  };
}

export function formatCount(value: number): string {
  return new Intl.NumberFormat("en-US").format(Math.round(value));
}

/**
 * The colours of the buffers of an algorithm, in their order: a fixed categorical order whose
 * neighbours stay apart for colour-blind readers too. A buffer keeps its colour in every view.
 */
export const BUFFER_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"];

export function bufferColors(algorithm: AlgorithmInfo | undefined): Record<string, string> {
  return Object.fromEntries(
    (algorithm?.buffers ?? []).map((buffer, index) => [buffer.name, BUFFER_COLORS[index % BUFFER_COLORS.length]!]),
  );
}

/** The colour of a buffer or of a private buffer (`name/private`), which takes its owner's. */
export function colorOfPath(colors: Record<string, string>, path: string): string {
  return colors[path.split("/")[0] ?? path] ?? "var(--gray-9)";
}

/** "Object-centric DFG (Liss et al., 2025)" → the model and who came up with it. */
export function splitLabel(label: string): { title: string; authors: string | null } {
  const match = /^(.*?)\s*\(([^()]+)\)$/.exec(label);
  return match ? { title: match[1]!, authors: match[2]! } : { title: label, authors: null };
}

/** Whether a heuristic can serve a buffer (the lifecycle heuristic needs types and activities). */
export function canServe(heuristic: HeuristicInfo, buffer: BufferInfo): boolean {
  return !heuristic.needs_lifecycle_values || buffer.lifecycle_values;
}

/** A heuristic with its default parameters, for a buffer. */
export function heuristicConfig(catalog: Catalog, name: string): HeuristicConfig {
  return { name, params: { ...(findHeuristic(catalog, name)?.default_params ?? {}) } };
}

/** Every buffer the heuristic can serve gets it; the others keep theirs. */
export function withHeuristicEverywhere(catalog: Catalog, algorithm: AlgorithmInfo, draft: Draft, name: string): Draft {
  const heuristic = findHeuristic(catalog, name);
  if (!heuristic) return draft;
  const buffers = { ...draft.buffers };
  for (const info of algorithm.buffers) {
    const current = buffers[info.name];
    if (current && canServe(heuristic, info)) buffers[info.name] = { ...current, heuristic: heuristicConfig(catalog, name) };
  }
  return { ...draft, buffers };
}

/** The heuristic all buffers share, if they do. */
export function sharedHeuristic(draft: Draft): string | null {
  const names = new Set(Object.values(draft.buffers).map((buffer) => buffer.heuristic?.name ?? "fifo"));
  return names.size === 1 ? [...names][0]! : null;
}

/** Capacities on a logarithmic slider: equal steps for 10, 100, 1000, … */
export const CAPACITY_STEPS = 400;

export function capacityMax(info: BufferInfo, capacity: number): number {
  return 10 ** Math.ceil(Math.log10(Math.max(info.default_capacity * 20, capacity, 1000)));
}

export function toSlider(capacity: number, max: number): number {
  return Math.round((Math.log(Math.max(1, capacity)) / Math.log(max)) * CAPACITY_STEPS);
}

export function fromSlider(position: number, max: number): number {
  const exact = Math.exp((position / CAPACITY_STEPS) * Math.log(max));
  // Round to two significant digits, so the slider lands on numbers one would type.
  const unit = 10 ** Math.max(0, Math.floor(Math.log10(exact)) - 1);
  return Math.max(1, Math.round(exact / unit) * unit);
}
