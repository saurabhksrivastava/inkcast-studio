import type { AppSettings, Job, LibraryPayload, Project, RecoveryStatus, SetupStatus } from "./types";

const BASE = window.location.protocol === "file:" ? "http://127.0.0.1:8765" : "";

async function json<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    throw new Error(await res.text());
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => json<{ ok: boolean }>("/api/health"),
  setupStatus: () => json<SetupStatus>("/api/setup/status"),
  setupRun: () => json<{ jobId: string }>("/api/setup/run", { method: "POST", body: JSON.stringify({ includeXtts: false }) }),
  library: () => json<LibraryPayload>("/api/library"),
  getProject: () => json<Project>("/api/project"),
  newProject: () => json<Project>("/api/project/new", { method: "POST", body: "{}" }),
  autosave: (project: Project) =>
    json<{ path: string; project: Project }>("/api/project/autosave", {
      method: "POST",
      body: JSON.stringify({ project }),
    }),
  saveProject: (project: Project, path?: string) =>
    json<{ path: string; project: Project }>("/api/project/save", {
      method: "POST",
      body: JSON.stringify({ project, path }),
    }),
  loadProject: (path: string) =>
    json<Project>("/api/project/load", { method: "POST", body: JSON.stringify({ project: {}, path }) }),
  applyTemplate: (templateId: string) =>
    json<Project>("/api/project/template", { method: "POST", body: JSON.stringify({ templateId }) }),
  parse: (script: string) => json("/api/script/parse", { method: "POST", body: JSON.stringify({ script }) }),
  generate: (project: Project) =>
    json<{ jobId: string }>("/api/generate", { method: "POST", body: JSON.stringify({ project }) }),
  retime: (project: Project, clipId: string, start: number) =>
    json<Project>("/api/timeline/retime", { method: "POST", body: JSON.stringify({ project, clipId, start }) }),
  exportMedia: (project: Project, format: string, extra: Record<string, unknown> = {}) =>
    json<{ jobId: string }>("/api/export", {
      method: "POST",
      body: JSON.stringify({ project, format, ...extra }),
    }),
  job: (id: string) => json<Job>(`/api/jobs/${id}`),
  importCharacter: (sourceDir: string, characterId: string, name: string) =>
    json("/api/characters/import", {
      method: "POST",
      body: JSON.stringify({ sourceDir, characterId, name }),
    }),
  updateCharacter: (id: string, body: Record<string, unknown>) =>
    json(`/api/characters/${id}`, { method: "POST", body: JSON.stringify(body) }),
  builderCatalog: () => json<{ options: Record<string, string[]>; defaults: Record<string, string> }>("/api/builder/catalog"),
  builderPreview: (recipe: Record<string, string>) =>
    json<{ layers: Record<string, string> }>("/api/builder/preview", { method: "POST", body: JSON.stringify({ recipe }) }),
  builderSave: (body: { recipe: Record<string, string>; name: string; characterId?: string; layers?: Record<string, string> }) =>
    json("/api/builder/save", { method: "POST", body: JSON.stringify(body) }),
  duplicateCharacter: (characterId: string, newId: string, name: string) =>
    json("/api/characters/duplicate", { method: "POST", body: JSON.stringify({ characterId, newId, name }) }),
  importMedia: (kind: "background" | "prop", filename: string, dataBase64: string, name?: string, projectId?: string) =>
    json("/api/media/import", {
      method: "POST",
      body: JSON.stringify({ kind, filename, dataBase64, name, projectId }),
    }),
  getSettings: () => json<AppSettings>("/api/settings"),
  saveSettings: (settings: Partial<AppSettings>) =>
    json<AppSettings>("/api/settings", { method: "POST", body: JSON.stringify(settings) }),
  recovery: () => json<RecoveryStatus>("/api/recovery"),
  restoreRecovery: () => json<Project>("/api/recovery/restore", { method: "POST", body: "{}" }),
  discardRecovery: () => json<{ ok: boolean }>("/api/recovery/discard", { method: "POST", body: "{}" }),
  fileUrl: (path: string) => `${BASE}/api/file?path=${encodeURIComponent(path)}`,
  previewUrl: (t: number) => `${BASE}/api/preview?t=${t.toFixed(3)}&n=${Date.now()}`,
};

export async function waitForJob(jobId: string, onProgress?: (job: Job) => void): Promise<Job> {
  for (;;) {
    const job = await api.job(jobId);
    onProgress?.(job);
    if (job.status === "done" || job.status === "error") return job;
    await new Promise((r) => setTimeout(r, 250));
  }
}
