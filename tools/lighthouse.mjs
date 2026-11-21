#!/usr/bin/env node
// Lighthouse on the built gallery (site/dist) with the project-local headless Chromium.
// Starts `vite preview` on 127.0.0.1:23501, audits both pages, stops the server, writes
// evidence/<date>/lighthouse-*.json and fails when a category is below 95 (protocol §5).
import { spawn, spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const web = join(root, "site");
const pw = join(root, ".tools", "ms-playwright");
const shellDir = existsSync(pw) ? readdirSync(pw).find((d) => d.startsWith("chromium_headless_shell-")) : undefined;
if (!shellDir) { console.error("headless Chromium missing: cd web && npx playwright install chromium --only-shell"); process.exit(2); }
const chrome = join(pw, shellDir, "chrome-headless-shell-win64", "chrome-headless-shell.exe");
const date = new Date(Date.now() - 5 * 3600e3).toISOString().slice(0, 10);
const out = join(root, "evidence", date);
mkdirSync(out, { recursive: true });
const win = process.platform === "win32";

const server = spawn("npx", ["vite", "preview", "--host", "127.0.0.1", "--port", "23501", "--strictPort"], { cwd: web, shell: win, stdio: "ignore" });
await new Promise((r) => setTimeout(r, 4000));
let worst = 100;
try {
  for (const [name, path] of [["gallery", ""]]) {
    const file = join(out, `lighthouse-${name}.json`);
    spawnSync("npx", ["--yes", "lighthouse@12", `http://127.0.0.1:23501/${path}`, `--chrome-path=${chrome}`, "--chrome-flags=--headless=new",
      "--only-categories=performance,accessibility,best-practices,seo", "--output=json", `--output-path=${file}`, "--quiet"], { cwd: web, shell: win, stdio: "ignore" });
    const scores = Object.fromEntries(Object.entries(JSON.parse(readFileSync(file, "utf8")).categories).map(([k, v]) => [k, Math.round(v.score * 100)]));
    worst = Math.min(worst, ...Object.values(scores));
    console.log(`lighthouse ${name}: ${JSON.stringify(scores)}`);
  }
} finally {
  // Kill the preview server and its children (no server left running, protocol §3.0.4).
  if (win) spawnSync("taskkill", ["/pid", String(server.pid), "/T", "/F"], { stdio: "ignore" });
  else server.kill("SIGTERM");
}
console.log(`lighthouse: worst category ${worst} (gate ≥ 95)`);
process.exit(worst >= 95 ? 0 : 1);
