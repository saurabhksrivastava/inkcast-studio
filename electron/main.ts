import { app, BrowserWindow, dialog, ipcMain, Menu } from "electron";
import { spawn, spawnSync, ChildProcess } from "child_process";
import * as fs from "fs";
import * as path from "path";
import {
  attachUpdater,
  checkForUpdates,
  currentVersion,
  downloadUpdate,
  installUpdate,
  reloadGithubAuth,
} from "./updater";

const ROOT = app.isPackaged ? process.resourcesPath : path.join(__dirname, "..");
const BACKEND_PORT = 8765;
let backend: ChildProcess | null = null;
let mainWindow: BrowserWindow | null = null;
let progressWindow: BrowserWindow | null = null;
let backendLog = "";
let backendSpawnError = "";
let backendStarted = false;
let quitting = false;

function userDataDir(): string {
  const dir = app.getPath("userData");
  fs.mkdirSync(dir, { recursive: true });
  return dir;
}

function setupLogPath(): string {
  return path.join(userDataDir(), "inkcast-setup.log");
}

function appendLog(line: string): void {
  const stamp = new Date().toISOString();
  fs.appendFileSync(setupLogPath(), `[${stamp}] ${line}\n`);
}

function venvDir(): string {
  if (!app.isPackaged) {
    const localWin = path.join(ROOT, ".venv", "Scripts", "python.exe");
    const localUnix = path.join(ROOT, ".venv", "bin", "python");
    if (fs.existsSync(localWin) || fs.existsSync(localUnix)) {
      return path.join(ROOT, ".venv");
    }
  }
  return path.join(userDataDir(), "venv");
}

function venvPython(dir = venvDir()): string {
  return process.platform === "win32" ? path.join(dir, "Scripts", "python.exe") : path.join(dir, "bin", "python");
}

function runtimeEnv(): NodeJS.ProcessEnv {
  const data = app.isPackaged ? userDataDir() : process.env.INKCAST_DATA || path.join(ROOT, "data");
  const vendor = app.isPackaged ? path.join(userDataDir(), "vendor") : process.env.INKCAST_VENDOR || path.join(ROOT, "vendor");
  fs.mkdirSync(data, { recursive: true });
  fs.mkdirSync(vendor, { recursive: true });
  return {
    ...process.env,
    INKCAST_ROOT: ROOT,
    INKCAST_DATA: data,
    INKCAST_VENDOR: vendor,
    PYTHONPATH: path.join(ROOT, "backend"),
    PYTHONUNBUFFERED: "1",
    PIP_DISABLE_PIP_VERSION_CHECK: "1",
  };
}

function progressHtml(): string {
  return `<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>InkCast Studio setup</title>
  <style>
    body { margin: 0; font-family: Segoe UI, sans-serif; background: #12141a; color: #e8ecf4; }
    main { padding: 28px; }
    h1 { margin: 0 0 8px; font-size: 22px; }
    p { color: #93a0b8; line-height: 1.45; }
    .bar { height: 10px; background: #222838; border-radius: 99px; overflow: hidden; margin: 18px 0; }
    .bar > span { display: block; height: 100%; width: 0%; background: #3dd6c6; }
    #log { white-space: pre-wrap; font: 12px Consolas, monospace; color: #c5d0e6; max-height: 180px; overflow: auto; }
  </style>
</head>
<body>
  <main>
    <h1>Setting up InkCast Studio</h1>
    <p id="status">Checking the local Python environment…</p>
    <div class="bar"><span id="fill"></span></div>
    <div id="log"></div>
  </main>
</body>
</html>`;
}

function showProgressWindow(): void {
  if (progressWindow && !progressWindow.isDestroyed()) return;
  progressWindow = new BrowserWindow({
    width: 640,
    height: 420,
    resizable: false,
    minimizable: false,
    maximizable: false,
    alwaysOnTop: true,
    backgroundColor: "#12141a",
    title: "InkCast Studio setup",
    autoHideMenuBar: true,
    webPreferences: { contextIsolation: true, nodeIntegration: false },
  });
  progressWindow.loadURL(`data:text/html;charset=utf-8,${encodeURIComponent(progressHtml())}`);
  progressWindow.on("closed", () => {
    progressWindow = null;
    if (!mainWindow && !quitting) app.quit();
  });
}

async function waitForProgressWindow(): Promise<void> {
  if (!progressWindow) return;
  if (!progressWindow.webContents.isLoading()) return;
  await new Promise<void>((resolve) => {
    const timer = setTimeout(() => resolve(), 4000);
    progressWindow?.webContents.once("did-finish-load", () => {
      clearTimeout(timer);
      resolve();
    });
  });
}

function setProgress(message: string, value?: number, detail?: string): void {
  appendLog(detail ? `${message} | ${detail}` : message);
  if (!progressWindow || progressWindow.isDestroyed()) return;
  const pct = value == null ? null : Math.max(0, Math.min(100, Math.round(value * 100)));
  const script = `
    document.getElementById("status").textContent = ${JSON.stringify(message)};
    ${pct == null ? "" : `document.getElementById("fill").style.width = "${pct}%";`}
    ${detail ? `document.getElementById("log").textContent = ${JSON.stringify(detail.slice(-4000))};` : ""}
  `;
  progressWindow.webContents.executeJavaScript(script).catch(() => undefined);
}

function closeProgressWindow(): void {
  if (progressWindow && !progressWindow.isDestroyed()) {
    progressWindow.removeAllListeners("closed");
    progressWindow.close();
  }
  progressWindow = null;
}

function showFatal(title: string, error: unknown): void {
  const raw = error instanceof Error ? error.message : String(error);
  const message = `${raw}\n\nDetails were written to:\n${setupLogPath()}`;
  appendLog(`FATAL ${title}: ${raw}`);
  dialog.showErrorBox(title, message.slice(0, 4000));
}

function runCommand(
  command: string,
  args: string[],
  options: { env?: NodeJS.ProcessEnv; cwd?: string; onLine?: (line: string) => void } = {}
): Promise<void> {
  return new Promise((resolve, reject) => {
    appendLog(`RUN ${command} ${args.join(" ")}`);
    const child = spawn(command, args, {
      cwd: options.cwd || ROOT,
      env: options.env || runtimeEnv(),
      windowsHide: true,
    });
    let output = "";
    const handle = (chunk: Buffer) => {
      const text = chunk.toString();
      output += text;
      for (const line of text.split(/\r?\n/)) {
        if (line.trim()) {
          appendLog(line.trim());
          options.onLine?.(line.trim());
        }
      }
    };
    child.stdout?.on("data", handle);
    child.stderr?.on("data", handle);
    child.on("error", (err) => reject(err));
    child.on("close", (code) => {
      if (code === 0) resolve();
      else reject(new Error(`${path.basename(command)} ${args.join(" ")} failed (${code}).\n${output.trim().slice(-3000)}`));
    });
  });
}

function windowsPythonCandidates(): string[] {
  const local = process.env.LOCALAPPDATA || "";
  const programFiles = process.env.ProgramFiles || "C:\\Program Files";
  const versions = ["313", "312", "311", "310"];
  const found: string[] = [];
  for (const version of versions) {
    found.push(path.join(local, "Programs", "Python", `Python${version}`, "python.exe"));
    found.push(path.join(programFiles, `Python${version}`, "python.exe"));
    found.push(`C:\\Python${version}\\python.exe`);
  }
  return found.filter((candidate) => fs.existsSync(candidate));
}

function probePython(command: string, prefixArgs: string[] = []): string | null {
  const probe = spawnSync(
    command,
    [...prefixArgs, "-c", "import sys; print(sys.version_info[0], sys.version_info[1]); print(sys.executable)"],
    {
      encoding: "utf8",
      windowsHide: true,
      timeout: 15000,
    }
  );
  if (probe.status !== 0 || !probe.stdout) return null;
  const [versionLine, executable] = probe.stdout.trim().split(/\r?\n/);
  const [major, minor] = versionLine.split(" ").map((part) => Number(part));
  if (!(major > 3 || (major === 3 && minor >= 10))) return null;
  return executable || command;
}

function findSystemPython(): string {
  const commands: Array<{ cmd: string; args: string[] }> =
    process.platform === "win32"
      ? [
          { cmd: "py", args: ["-3"] },
          { cmd: "python", args: [] },
          { cmd: "python3", args: [] },
          ...windowsPythonCandidates().map((cmd) => ({ cmd, args: [] as string[] })),
        ]
      : [
          { cmd: "python3", args: [] },
          { cmd: "python", args: [] },
        ];
  for (const candidate of commands) {
    const executable = probePython(candidate.cmd, candidate.args);
    if (executable) return executable;
  }
  throw new Error(
    "Python 3.10 or newer was not found. Install Python from https://www.python.org/downloads/ and enable Add python.exe to PATH, then reopen InkCast Studio."
  );
}

function pythonReady(pythonPath: string): boolean {
  if (!fs.existsSync(pythonPath)) return false;
  const probe = spawnSync(
    pythonPath,
    ["-c", "import numpy, fastapi, uvicorn, PIL, soundfile, pydantic, kokoro_onnx, onnxruntime"],
    {
      encoding: "utf8",
      env: runtimeEnv(),
      windowsHide: true,
      timeout: 30000,
    }
  );
  if (probe.status !== 0) {
    appendLog(`Python environment is not ready: ${pythonPath}\n${probe.stderr || probe.stdout || ""}`);
    return false;
  }
  return true;
}

type SetupStatus = {
  ffmpeg?: boolean;
  espeak?: boolean;
  rhubarb?: boolean;
  kokoro?: boolean;
  piper?: boolean;
  offlineReady?: boolean;
};

function readSetupStatus(pythonPath: string): SetupStatus | null {
  const probe = spawnSync(pythonPath, ["-m", "studio", "status"], {
    encoding: "utf8",
    env: runtimeEnv(),
    windowsHide: true,
    timeout: 30000,
    cwd: ROOT,
  });
  if (probe.status !== 0 || !probe.stdout) {
    appendLog(`studio status failed: ${probe.stderr || probe.stdout || probe.error || ""}`);
    return null;
  }
  try {
    return JSON.parse(probe.stdout) as SetupStatus;
  } catch (error) {
    appendLog(`studio status JSON parse failed: ${String(error)}\n${probe.stdout}`);
    return null;
  }
}

function modelsReady(pythonPath: string): boolean {
  const status = readSetupStatus(pythonPath);
  if (!status) return false;
  return Boolean(status.kokoro && status.rhubarb && status.ffmpeg);
}

async function ensurePythonEnv(): Promise<string> {
  const target = venvDir();
  const current = venvPython(target);
  if (pythonReady(current)) return current;

  setProgress("Looking for Python 3.10+", 0.05);
  const systemPython = findSystemPython();
  appendLog(`Using system Python ${systemPython}`);
  setProgress("Creating a virtual environment in user data", 0.12);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  if (fs.existsSync(target) && !fs.existsSync(current)) {
    fs.rmSync(target, { recursive: true, force: true });
  }
  await runCommand(systemPython, ["-m", "venv", target], {
    onLine: (line) => setProgress("Creating a virtual environment in user data", 0.15, line),
  });
  const created = venvPython(target);
  if (!fs.existsSync(created)) {
    throw new Error(`Virtual environment was created, but Python was not found at ${created}.`);
  }
  setProgress("Installing Python packages", 0.22);
  await runCommand(created, ["-m", "pip", "install", "--upgrade", "pip"], {
    onLine: (line) => setProgress("Installing Python packages", 0.28, line),
  });
  const requirements = path.join(ROOT, "backend", "requirements.txt");
  if (!fs.existsSync(requirements)) {
    throw new Error(`Missing Python requirements file: ${requirements}`);
  }
  await runCommand(created, ["-m", "pip", "install", "-r", requirements], {
    onLine: (line) => setProgress("Installing Python packages", 0.42, line),
  });
  if (!pythonReady(created)) {
    throw new Error("Python packages installed, but InkCast still cannot import numpy and the other backend modules.");
  }
  return created;
}

async function ensureRuntime(): Promise<string> {
  appendLog(`Starting InkCast Studio packaged=${app.isPackaged} root=${ROOT} userData=${userDataDir()}`);
  const existingPython = venvPython();
  const pythonOk = pythonReady(existingPython);
  const setupOk = pythonOk && modelsReady(existingPython);
  if (pythonOk && setupOk) return existingPython;

  showProgressWindow();
  await waitForProgressWindow();
  setProgress("Preparing the local studio environment", 0.02);

  const pythonPath = pythonOk ? existingPython : await ensurePythonEnv();
  if (!modelsReady(pythonPath)) {
    setProgress("Downloading models and tools", 0.55);
    await runCommand(pythonPath, ["-m", "studio", "setup"], {
      env: runtimeEnv(),
      onLine: (line) => {
        const match = line.match(/^\[\s*([0-9.]+)%\]\s+(.*)$/);
        if (match) setProgress(match[2], 0.55 + (Number(match[1]) / 100) * 0.4, line);
        else setProgress("Downloading models and tools", 0.7, line);
      },
    });
    const status = readSetupStatus(pythonPath);
    if (!status?.kokoro) {
      throw new Error("Model download finished, but the Kokoro voice model is still missing. Check the setup log and your internet connection, then reopen InkCast Studio.");
    }
  }

  setProgress("Starting InkCast Studio", 0.98);
  return pythonPath;
}

async function backendAlive(): Promise<boolean> {
  try {
    const res = await fetch(`http://127.0.0.1:${BACKEND_PORT}/api/health`);
    return res.ok;
  } catch {
    return false;
  }
}

function startBackend(pythonPath: string): void {
  backendLog = "";
  backendSpawnError = "";
  backendStarted = false;
  appendLog(`Starting backend with ${pythonPath}`);
  backend = spawn(pythonPath, ["-m", "studio", "serve", "--host", "127.0.0.1", "--port", String(BACKEND_PORT)], {
    cwd: ROOT,
    env: runtimeEnv(),
    windowsHide: true,
  });
  const capture = (chunk: Buffer) => {
    const text = chunk.toString();
    backendLog = (backendLog + text).slice(-8000);
    appendLog(text.trim());
  };
  backend.stdout?.on("data", capture);
  backend.stderr?.on("data", capture);
  backend.on("error", (err) => {
    backendSpawnError = err.message;
    backendLog += `\n${err.message}`;
    appendLog(`Backend spawn error: ${err.message}`);
  });
  backend.on("exit", (code) => {
    appendLog(`Backend exited with code ${code}`);
    if (!quitting && backendStarted && code) {
      showFatal("InkCast Studio backend stopped", backendLog || `Backend exited with code ${code}`);
    }
  });
}

async function waitForBackend(timeoutMs = 60000): Promise<void> {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    if (backendSpawnError) {
      throw new Error(backendSpawnError);
    }
    if (backend && backend.exitCode != null) {
      throw new Error(backendLog || `InkCast backend exited with code ${backend.exitCode}`);
    }
    try {
      const res = await fetch(`http://127.0.0.1:${BACKEND_PORT}/api/health`);
      if (res.ok) {
        backendStarted = true;
        return;
      }
    } catch {
      // retry
    }
    await new Promise((r) => setTimeout(r, 250));
  }
  throw new Error(backendLog || "InkCast backend did not start");
}

function uiIndexPath(): string {
  return path.join(ROOT, "dist", "index.html");
}

async function backendServesUi(): Promise<boolean> {
  try {
    const res = await fetch(`http://127.0.0.1:${BACKEND_PORT}/`);
    const text = await res.text();
    return res.ok && text.includes("InkCast Studio") && !text.includes("could not load its interface");
  } catch {
    return false;
  }
}

function installAppMenu(): void {
  const menu = Menu.buildFromTemplate([
    {
      label: "File",
      submenu: [{ role: "quit", label: "Exit" }],
    },
    {
      label: "Help",
      submenu: [
        {
          label: "Check for updates",
          click: () => {
            if (mainWindow && !mainWindow.isDestroyed()) {
              mainWindow.webContents.send("updates:menu-check");
            } else {
              void checkForUpdates(true);
            }
          },
        },
      ],
    },
  ]);
  Menu.setApplicationMenu(menu);
}

async function createWindow(): Promise<void> {
  mainWindow = new BrowserWindow({
    width: 1680,
    height: 1000,
    minWidth: 1280,
    minHeight: 800,
    backgroundColor: "#12141a",
    title: "InkCast Studio",
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });
  installAppMenu();
  attachUpdater(() => mainWindow);

  mainWindow.webContents.on("did-fail-load", (_event, code, description, url) => {
    if (code === -3) return;
    showFatal("InkCast Studio UI failed to load", `${description} (${code})\n${url}`);
  });
  mainWindow.on("closed", () => {
    mainWindow = null;
  });

  const devUrl = process.env.INKCAST_DEV_URL;
  if (devUrl) {
    await mainWindow.loadURL(devUrl);
    return;
  }

  if (await backendServesUi()) {
    await mainWindow.loadURL(`http://127.0.0.1:${BACKEND_PORT}/`);
    return;
  }

  const uiIndex = uiIndexPath();
  if (fs.existsSync(uiIndex)) {
    appendLog(`Backend did not serve the UI; loading ${uiIndex} from disk`);
    await mainWindow.loadFile(uiIndex);
    return;
  }

  throw new Error(
    `The studio interface is missing. Expected ${uiIndex} beside the packaged backend. Python cannot read the UI from app.asar, so a complete installer must copy dist into resources/dist.`
  );
}

app.whenReady().then(async () => {
  try {
    const pythonPath = await ensureRuntime();
    if (!(await backendAlive())) {
      startBackend(pythonPath);
    } else {
      backendStarted = true;
    }
    await waitForBackend();
    await createWindow();
    closeProgressWindow();
  } catch (error) {
    closeProgressWindow();
    showFatal("InkCast Studio could not start", error);
    quitting = true;
    app.quit();
  }
});

app.on("window-all-closed", () => {
  quitting = true;
  if (backend) backend.kill();
  if (process.platform !== "darwin") app.quit();
});

app.on("before-quit", () => {
  quitting = true;
  if (backend) backend.kill();
});

ipcMain.handle("dialog:openProject", async () => {
  const result = await dialog.showOpenDialog({
    filters: [{ name: "InkCast Project", extensions: ["json"] }],
    properties: ["openFile"],
  });
  return result.canceled ? null : result.filePaths[0];
});

ipcMain.handle("dialog:saveProject", async () => {
  const result = await dialog.showSaveDialog({
    filters: [{ name: "InkCast Project", extensions: ["json"] }],
  });
  return result.canceled ? null : result.filePath;
});

ipcMain.handle("dialog:saveExport", async (_evt, defaultName: string, ext: string) => {
  const result = await dialog.showSaveDialog({
    defaultPath: defaultName,
    filters: [{ name: ext.toUpperCase(), extensions: [ext] }],
  });
  return result.canceled ? null : result.filePath;
});

ipcMain.handle("dialog:openDirectory", async () => {
  const result = await dialog.showOpenDialog({ properties: ["openDirectory"] });
  return result.canceled ? null : result.filePaths[0];
});

ipcMain.handle("app:version", () => currentVersion());
ipcMain.handle("updates:check", async (_evt, manual: boolean) => checkForUpdates(Boolean(manual)));
ipcMain.handle("updates:download", async () => {
  await downloadUpdate();
});
ipcMain.handle("updates:install", () => {
  installUpdate();
});
ipcMain.handle("updates:reloadAuth", () => {
  reloadGithubAuth();
});
