#!/usr/bin/env node
/**
 * Repair Electron when npm skipped install scripts (common on Node 22+/26 with
 * ignore-scripts or blocked lifecycle hooks). Downloads the official binary if needed.
 */
const { spawnSync } = require("child_process");
const fs = require("fs");
const https = require("https");
const os = require("os");
const path = require("path");
const { pipeline } = require("stream");
const { promisify } = require("util");
const zlib = require("zlib");

const pipe = promisify(pipeline);
const root = path.resolve(__dirname, "..");
const electronDir = path.join(root, "node_modules", "electron");
const pkgPath = path.join(electronDir, "package.json");

function electronBinary() {
  const dist = path.join(electronDir, "dist");
  if (process.platform === "win32") return path.join(dist, "electron.exe");
  if (process.platform === "darwin") return path.join(dist, "Electron.app", "Contents", "MacOS", "Electron");
  return path.join(dist, "electron");
}

function platformTag() {
  if (process.platform === "win32") return "win32";
  if (process.platform === "darwin") return "darwin";
  return "linux";
}

function archTag() {
  if (process.arch === "arm64") return "arm64";
  return "x64";
}

function download(url, dest) {
  return new Promise((resolve, reject) => {
    const file = fs.createWriteStream(dest);
    const get = (current) => {
      https
        .get(current, (res) => {
          if (res.statusCode && res.statusCode >= 300 && res.statusCode < 400 && res.headers.location) {
            res.resume();
            get(res.headers.location);
            return;
          }
          if (res.statusCode !== 200) {
            reject(new Error(`Download failed ${res.statusCode} for ${current}`));
            return;
          }
          res.pipe(file);
          file.on("finish", () => file.close(() => resolve(dest)));
        })
        .on("error", reject);
    };
    get(url);
  });
}

function extractZip(zipPath, dest) {
  fs.mkdirSync(dest, { recursive: true });
  if (process.platform === "win32") {
    const result = spawnSync(
      "powershell",
      ["-NoProfile", "-Command", `Expand-Archive -Force -Path '${zipPath}' -DestinationPath '${dest}'`],
      { stdio: "inherit" }
    );
    if (result.status !== 0) throw new Error("Failed to extract Electron zip");
    return;
  }
  const result = spawnSync("unzip", ["-o", zipPath, "-d", dest], { stdio: "inherit" });
  if (result.status !== 0) throw new Error("Failed to extract Electron zip");
}

async function main() {
  if (!fs.existsSync(pkgPath)) {
    console.error("Electron is not installed. Run npm install first.");
    process.exit(1);
  }
  const version = JSON.parse(fs.readFileSync(pkgPath, "utf8")).version;
  const binary = electronBinary();
  if (fs.existsSync(binary)) {
    console.log("Electron binary is present:", binary);
    return;
  }

  const installJs = path.join(electronDir, "install.js");
  if (fs.existsSync(installJs)) {
    console.log("Running Electron install.js…");
    const rebuilt = spawnSync(process.execPath, [installJs], { stdio: "inherit", cwd: electronDir });
    if (rebuilt.status === 0 && fs.existsSync(binary)) {
      console.log("Electron installed via install.js");
      return;
    }
  }

  const name = `electron-v${version}-${platformTag()}-${archTag()}.zip`;
  const url = `https://github.com/electron/electron/releases/download/v${version}/${name}`;
  const zipPath = path.join(os.tmpdir(), name);
  console.log("Downloading", url);
  await download(url, zipPath);
  const dist = path.join(electronDir, "dist");
  fs.rmSync(dist, { recursive: true, force: true });
  extractZip(zipPath, dist);
  fs.writeFileSync(path.join(electronDir, "path.txt"), process.platform === "win32" ? "electron.exe" : "electron");
  if (!fs.existsSync(binary)) {
    throw new Error("Electron failed to install correctly after direct download");
  }
  console.log("Electron binary downloaded to", binary);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
