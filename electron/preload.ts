import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("inkcast", {
  openProject: () => ipcRenderer.invoke("dialog:openProject"),
  saveProject: () => ipcRenderer.invoke("dialog:saveProject"),
  saveExport: (defaultName: string, ext: string) => ipcRenderer.invoke("dialog:saveExport", defaultName, ext),
  openDirectory: () => ipcRenderer.invoke("dialog:openDirectory"),
  checkForUpdates: (manual = false) => ipcRenderer.invoke("updates:check", manual),
  downloadUpdate: () => ipcRenderer.invoke("updates:download"),
  installUpdate: () => ipcRenderer.invoke("updates:install"),
  reloadUpdateAuth: () => ipcRenderer.invoke("updates:reloadAuth"),
  getAppVersion: () => ipcRenderer.invoke("app:version"),
  onUpdateEvent: (callback: (event: unknown) => void) => {
    const listener = (_event: unknown, payload: unknown) => callback(payload);
    ipcRenderer.on("updates:event", listener);
    return () => ipcRenderer.removeListener("updates:event", listener);
  },
  onMenuCheckUpdates: (callback: () => void) => {
    const listener = () => callback();
    ipcRenderer.on("updates:menu-check", listener);
    return () => ipcRenderer.removeListener("updates:menu-check", listener);
  },
});
