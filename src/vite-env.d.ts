/// <reference types="vite/client" />

interface InkcastBridge {
  openProject: () => Promise<string | null>;
  saveProject: () => Promise<string | null>;
  saveExport: (defaultName: string, ext: string) => Promise<string | null>;
  openDirectory: () => Promise<string | null>;
  checkForUpdates: (manual?: boolean) => Promise<{ started: boolean; message?: string }>;
  downloadUpdate: () => Promise<void>;
  installUpdate: () => Promise<void>;
  reloadUpdateAuth: () => Promise<void>;
  getAppVersion: () => Promise<string>;
  onUpdateEvent: (callback: (event: import("./types").UpdateEvent) => void) => () => void;
  onMenuCheckUpdates: (callback: () => void) => () => void;
}

interface Window {
  inkcast?: InkcastBridge;
}
