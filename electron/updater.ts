import { app, BrowserWindow } from "electron";
import { autoUpdater, UpdateInfo } from "electron-updater";
import * as fs from "fs";
import * as path from "path";

export type UpdateEvent =
  | { type: "checking"; manual: boolean }
  | { type: "available"; version: string; currentVersion: string; notes: string; manual: boolean }
  | { type: "not-available"; version: string; manual: boolean }
  | { type: "progress"; percent: number }
  | { type: "downloaded"; version: string }
  | { type: "error"; message: string; manual: boolean }
  | { type: "disabled"; message: string; manual: boolean };

type SendFn = (event: UpdateEvent) => void;

let sendEvent: SendFn = () => undefined;
let lastManual = false;
let listenersReady = false;

function settingsFile(): string {
  const data = app.isPackaged
    ? app.getPath("userData")
    : process.env.INKCAST_DATA || path.join(__dirname, "..", "data");
  return path.join(data, "settings.json");
}

function readGithubToken(): string {
  try {
    const raw = fs.readFileSync(settingsFile(), "utf8");
    const parsed = JSON.parse(raw) as { githubToken?: unknown };
    const stored = String(parsed.githubToken || "").trim();
    if (stored) return stored;
  } catch {
    // Settings may not exist yet on first launch.
  }
  return String(process.env.GH_TOKEN || process.env.GITHUB_TOKEN || "").trim();
}

function applyGithubAuth(): void {
  const token = readGithubToken();
  if (token) {
    process.env.GH_TOKEN = token;
    autoUpdater.requestHeaders = {
      Authorization: `token ${token}`,
    };
    return;
  }
  autoUpdater.requestHeaders = null;
}

function stripHtml(value: string): string {
  return value
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<\/p>/gi, "\n")
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .trim();
}

function formatNotes(info: UpdateInfo): string {
  const notes = info.releaseNotes;
  if (!notes) return "No release notes were published for this version.";
  if (typeof notes === "string") {
    const text = stripHtml(notes);
    return text || "No release notes were published for this version.";
  }
  const text = notes
    .map((entry) => {
      const body = stripHtml(String(entry.note || ""));
      return body ? `${entry.version}\n${body}` : entry.version;
    })
    .filter(Boolean)
    .join("\n\n");
  return text || "No release notes were published for this version.";
}

function safeError(error: unknown): string {
  let message = error instanceof Error ? error.message : String(error);
  const token = readGithubToken();
  if (token) message = message.split(token).join("[redacted]");
  if (!readGithubToken() && /404|401|403|Not Found|authentication/i.test(message)) {
    message +=
      " If the GitHub repository is private, add a GH_TOKEN in Settings. Making the repository public removes that need.";
  }
  return message;
}

function emit(event: UpdateEvent): void {
  sendEvent(event);
}

function ensureListeners(): void {
  if (listenersReady) return;
  listenersReady = true;
  autoUpdater.autoDownload = false;
  autoUpdater.autoInstallOnAppQuit = true;
  autoUpdater.allowDowngrade = false;
  autoUpdater.logger = {
    info: (message?: unknown) => console.log(String(message ?? "")),
    warn: (message?: unknown) => console.warn(String(message ?? "")),
    error: (message?: unknown) => console.error(safeError(message)),
    debug: () => undefined,
  };

  autoUpdater.on("checking-for-update", () => {
    emit({ type: "checking", manual: lastManual });
  });
  autoUpdater.on("update-available", (info) => {
    emit({
      type: "available",
      version: info.version,
      currentVersion: app.getVersion(),
      notes: formatNotes(info),
      manual: lastManual,
    });
  });
  autoUpdater.on("update-not-available", (info) => {
    emit({ type: "not-available", version: info.version || app.getVersion(), manual: lastManual });
  });
  autoUpdater.on("download-progress", (progress) => {
    emit({ type: "progress", percent: Math.max(0, Math.min(100, progress.percent || 0)) });
  });
  autoUpdater.on("update-downloaded", (info) => {
    emit({ type: "downloaded", version: info.version });
  });
  autoUpdater.on("error", (error) => {
    emit({ type: "error", message: safeError(error), manual: lastManual });
  });
}

export function attachUpdater(getWindow: () => BrowserWindow | null): void {
  sendEvent = (event) => {
    const win = getWindow();
    if (win && !win.isDestroyed()) {
      win.webContents.send("updates:event", event);
    }
  };
  ensureListeners();
}

export function reloadGithubAuth(): void {
  applyGithubAuth();
}

export async function checkForUpdates(manual = false): Promise<{ started: boolean; message?: string }> {
  lastManual = manual;
  if (!app.isPackaged) {
    const message = "Updates are checked from the installed Windows app against GitHub Releases.";
    emit({ type: "disabled", message, manual });
    return { started: false, message };
  }
  ensureListeners();
  applyGithubAuth();
  try {
    await autoUpdater.checkForUpdates();
    return { started: true };
  } catch (error) {
    const message = safeError(error);
    emit({ type: "error", message, manual });
    return { started: false, message };
  }
}

export async function downloadUpdate(): Promise<void> {
  applyGithubAuth();
  await autoUpdater.downloadUpdate();
}

export function installUpdate(): void {
  autoUpdater.quitAndInstall(false, true);
}

export function currentVersion(): string {
  return app.getVersion();
}
