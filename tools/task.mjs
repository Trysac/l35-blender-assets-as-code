#!/usr/bin/env node
// Trysac Low-Poly Sampler task runner — the `make` targets in Node (no dependencies), so they run
// on machines without GNU make. `make <target>` delegates here.
//
//   node tools/task.mjs <setup|doctor|lint|test|build|validate|godot|site|ci|e2e|eval|release|report|deploy|clean>
//
// Every ci/e2e/eval run appends one line to devlog/ci.jsonl (protocol §4.2). Blender, exports and
// renders run in series (low-power laptop); parallelism of tests is capped at 2; nothing is left
// running.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync, appendFileSync, rmSync } from "node:fs";
import { join, dirname, delimiter } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const isWin = process.platform === "win32";
const tools = join(root, ".tools");
const env = { ...process.env, PLAYWRIGHT_BROWSERS_PATH: join(tools, "ms-playwright"), PYTHONDONTWRITEBYTECODE: "1" };
const venvPy = join(tools, "venv", isWin ? "Scripts/python.exe" : "bin/python");
const py = existsSync(venvPy) ? venvPy : isWin ? "python" : "python3";
const blender = env.BLENDER ?? join(tools, "blender", isWin ? "blender.exe" : "blender");
const SITE = join(root, "site");
const today = new Date(Date.now() - 5 * 3600 * 1000).toISOString().slice(0, 10);
const evidenceDir = join(root, "evidence", today);

function sh(cmd, args, opts = {}) {
  const r = spawnSync(cmd, args, { cwd: opts.cwd ?? root, env, stdio: opts.capture ? "pipe" : "inherit", shell: opts.shell ?? false, encoding: "utf8", maxBuffer: 256 * 1024 * 1024 });
  if (r.error) return { code: 127, out: String(r.error), err: "" };
  return { code: r.status ?? 1, out: r.stdout ?? "", err: r.stderr ?? "" };
}
const tail = (s, n) => s.trim().split("\n").slice(-n).join("\n");
const lastLine = (s) => s.trim().split("\n").pop() ?? "";

const results = [];
const tests = { total: 0, failed: 0 };
function step(name, fn) {
  const t0 = Date.now();
  let res;
  try { res = fn(); } catch (e) { res = { ok: false, detail: String(e?.stack ?? e) }; }
  const ms = Date.now() - t0;
  results.push({ name, ok: res.ok, skipped: !!res.skipped, ms, detail: res.detail ?? "" });
  console.log(`\n[${res.skipped ? "SKIP" : res.ok ? " OK " : "FAIL"}] ${name} (${(ms / 1000).toFixed(1)} s)${res.detail ? " — " + res.detail : ""}`);
  return res.ok;
}

const blenderRun = (script, args) => sh(blender, ["-b", "--factory-startup", "--offline-mode", "--python-exit-code", "1", "-P", join(root, "tools", script), "--", ...args], { capture: true });

const steps = {
  ruff: () => {
    const a = sh(py, ["-m", "ruff", "check", "."], { capture: true });
    const b = sh(py, ["-m", "ruff", "format", "--check", "tk_assets", "tools", "tests"], { capture: true });
    if (a.code || b.code) process.stdout.write(tail(a.out + b.out, 20) + "\n");
    return { ok: a.code === 0 && b.code === 0, detail: a.code || b.code ? "run `ruff check --fix . && ruff format tk_assets tools tests`" : "ruff check + format" };
  },
  pytest: () => {
    const r = sh(py, ["-m", "pytest", "-p", "no:cacheprovider", "-q", "--cov", "--cov-report=term", "--cov-fail-under=85", "--junitxml", "evidence/local/pytest.xml"], { capture: true });
    process.stdout.write(tail(r.out, 6) + "\n");
    let total = 0, failed = 0, cov = "";
    try {
      const x = readFileSync(join(root, "evidence", "local", "pytest.xml"), "utf8");
      const m = /tests="(\d+)"[^>]*?failures="(\d+)"|failures="(\d+)"[^>]*?tests="(\d+)"/.exec(x);
      const e = /errors="(\d+)"/.exec(x);
      if (m) { total = +(m[1] ?? m[4]); failed = +(m[2] ?? m[3]) + +(e?.[1] ?? 0); }
    } catch { /* no report */ }
    const c = /TOTAL\s+\d+\s+\d+\s+(\d+)%/.exec(r.out);
    if (c) cov = c[1];
    tests.total += total; tests.failed += failed;
    return { ok: r.code === 0, detail: `${total} tests, ${failed} failed, tk_assets coverage ${cov} % (gate ≥ 85 %)` };
  },
  build: () => {
    if (!existsSync(blender)) return { ok: false, detail: "Blender missing: node tools/bootstrap.mjs blender" };
    const r = blenderRun("run.py", ["build-all"]);
    const fails = r.out.split("\n").filter((l) => l.startsWith("FAIL"));
    if (fails.length) console.log(fails.slice(0, 20).join("\n"));
    return { ok: r.code === 0, detail: lastLine(r.out.split("\n").filter((l) => l.startsWith("built")).join("\n")) };
  },
  compose: () => {
    const r = blenderRun("compose.py", []);
    const lines = r.out.split("\n").filter((l) => l.startsWith("scene"));
    return { ok: r.code === 0 && lines.length === 3, detail: lines.map((l) => l.replace(/, \d+ distinct meshes/, "")).join("; ") };
  },
  validate: () => {
    const r = sh(py, [join("tools", "validate.py")], { capture: true });
    process.stdout.write(tail(r.out, 6) + "\n");
    return { ok: r.code === 0, detail: lastLine(r.out) };
  },
  release: () => {
    const r = sh(py, [join("tools", "release.py")], { capture: true });
    process.stdout.write(r.out);
    return { ok: r.code === 0, detail: r.out.trim().split("\n").map((l) => l.replace("TrysacLowPolySampler_", "")).join("; ") };
  },
  godot: () => {
    if (!existsSync(join(tools, "godot"))) return { ok: false, detail: "Godot missing: node tools/bootstrap.mjs godot" };
    const r = sh(py, [join("tools", "godot_smoke.py")], { capture: true });
    process.stdout.write(tail(r.out, 6) + "\n");
    return { ok: r.code === 0, detail: lastLine(r.out) };
  },
  "site-check": () => {
    const r = sh("npm", ["run", "check", "--silent"], { cwd: SITE, shell: isWin, capture: true });
    if (r.code) process.stdout.write(r.out + r.err);
    return { ok: r.code === 0, detail: lastLine(r.out) };
  },
  "site-test": () => {
    const r = sh("npx", ["vitest", "run", "--maxWorkers=2"], { cwd: SITE, shell: isWin, capture: true });
    const m = /Tests\s+(\d+) passed(?:.*?(\d+) failed)?/.exec(r.out);
    if (m) { tests.total += +m[1] + +(m[2] ?? 0); tests.failed += +(m[2] ?? 0); }
    if (r.code) process.stdout.write(tail(r.out, 20));
    return { ok: r.code === 0, detail: m ? `${m[1]} vitest cases` : "" };
  },
  gitleaks: () => {
    const r = sh("gitleaks", ["git", "--no-banner", "--redact", "-c", ".gitleaks.toml", "."], { capture: true });
    return { ok: r.code === 0, detail: r.code === 0 ? "no leaks" : tail(r.out + r.err, 5) };
  },
  audit: () => {
    const r = sh("npm", ["audit", "--audit-level=high"], { cwd: SITE, shell: isWin, capture: true });
    const p = sh(py, ["-m", "pip", "check"], { capture: true });
    return { ok: r.code === 0 && p.code === 0, detail: `npm: ${r.code === 0 ? "0 high" : "high findings"}; pip check: ${p.code === 0 ? "ok" : "broken"}` };
  },
  manifest: () => {
    const r = sh("node", ["tools/validate-manifest.mjs"], { capture: true });
    if (r.code === 2) return { ok: true, skipped: true, detail: "platform schema checkout not found" };
    return { ok: r.code === 0, detail: lastLine(r.out + r.err) };
  },
  devlog: () => {
    const r = sh(py, [join("tools", "devlog-lint.py")], { capture: true });
    return { ok: r.code === 0, detail: lastLine(r.out) };
  },
};

function run(names) { for (const n of names) step(n, steps[n]); }

function gitInfo() {
  return { branch: sh("git", ["rev-parse", "--abbrev-ref", "HEAD"], { capture: true }).out.trim(), sha: sh("git", ["rev-parse", "--short", "HEAD"], { capture: true }).out.trim() };
}

function record(target, t0) {
  const failed = results.filter((r) => !r.ok && !r.skipped);
  const { branch, sha } = gitInfo();
  const at = new Date(Date.now() - 5 * 3600 * 1000).toISOString().replace(/\.\d{3}Z$/, "-05:00");
  const line = {
    schema: "devlog.v1", type: "ci", at, branch, sha, target, conclusion: failed.length ? "failure" : "success",
    minutes: Math.round(((Date.now() - t0) / 60000) * 100) / 100, failed_step: failed[0]?.name ?? null,
    tests_total: tests.total, tests_failed: tests.failed,
    steps: results.map((r) => ({ name: r.name, ok: r.ok, skipped: r.skipped, seconds: Math.round(r.ms / 100) / 10 })),
  };
  appendFileSync(join(root, "devlog", "ci.jsonl"), JSON.stringify(line) + "\n");
  mkdirSync(join(root, "evidence", "local"), { recursive: true });
  writeFileSync(join(root, "evidence", "local", `${target}-summary.json`), JSON.stringify({ ...line, details: results }, null, 1) + "\n");
  if (process.argv.includes("--save-evidence") || target !== "ci") {
    mkdirSync(evidenceDir, { recursive: true });
    writeFileSync(join(evidenceDir, `${target}-summary.json`), JSON.stringify({ ...line, details: results }, null, 1) + "\n");
  }
  console.log(`\n${target}: ${line.conclusion} in ${line.minutes} min — ${results.length - failed.length}/${results.length} steps ok, ${tests.total} tests, ${tests.failed} failed`);
  return failed.length ? 1 : 0;
}

const CI = ["ruff", "pytest", "build", "compose", "validate", "release", "godot", "site-check", "site-test", "manifest", "devlog", "gitleaks", "audit"];

const targets = {
  setup() {
    let r = sh("node", ["tools/bootstrap.mjs"]);
    if (r.code) return r.code;
    if (!existsSync(venvPy)) sh(isWin ? "python" : "python3", ["-m", "venv", join(tools, "venv")]);
    r = sh(venvPy, ["-m", "pip", "install", "-q", "-r", "requirements-dev.txt"]);
    if (r.code) return r.code;
    sh("npm", ["ci", "--no-fund", "--no-audit"], { cwd: SITE, shell: isWin });
    sh("npx", ["playwright", "install", "chromium", "--only-shell"], { cwd: SITE, shell: isWin });
    sh("git", ["config", "core.hooksPath", ".githooks"]);
    console.log("setup done: Blender + Godot in .tools/, Python venv, site deps, pre-push hook");
    return 0;
  },
  doctor() {
    const rows = [];
    const check = (n, ok, fix) => rows.push(`${ok ? "ok  " : "MISS"} ${n}${ok ? "" : "  → " + fix}`);
    check("Blender 4.5 LTS (.tools/blender or BLENDER)", existsSync(blender), "node tools/bootstrap.mjs blender");
    check("Godot 4 (.tools/godot) for the engine smoke test", existsSync(join(tools, "godot")), "node tools/bootstrap.mjs godot");
    check("Python venv with pytest/ruff/jsonschema", existsSync(venvPy), "node tools/task.mjs setup");
    check("site/node_modules (gallery, gltf-validator)", existsSync(join(SITE, "node_modules")), "cd site && npm ci");
    check("gitleaks", sh(isWin ? "where" : "which", ["gitleaks"], { capture: true }).code === 0, "winget install Gitleaks.Gitleaks");
    check("Unity 6 / Unreal 5 engine runner (import verification)", false, "needs-miguel: docs/handoff/miguel-checklist.md");
    check("CLOUDFLARE_API_TOKEN + PORTFOLIO_DOMAIN (gallery deploy)", !!env.CLOUDFLARE_API_TOKEN && !!env.PORTFOLIO_DOMAIN, "needs-miguel");
    console.log(rows.join("\n"));
    return 0;
  },
  lint() { run(["ruff", "site-check"]); return results.some((r) => !r.ok) ? 1 : 0; },
  test() { run(["pytest", "site-test"]); return results.some((r) => !r.ok) ? 1 : 0; },
  build() { run(["build", "compose"]); return results.some((r) => !r.ok) ? 1 : 0; },
  validate() { run(["validate"]); return results.some((r) => !r.ok) ? 1 : 0; },
  godot() { run(["godot"]); return results.some((r) => !r.ok) ? 1 : 0; },
  release() { run(["build", "compose", "validate", "release"]); return results.some((r) => !r.ok) ? 1 : 0; },
  ci() { const t0 = Date.now(); run(CI); return record("ci", t0); },
  e2e() {
    const t0 = Date.now();
    step("site-build", () => {
      const r = sh("npm", ["run", "build", "--silent"], { cwd: SITE, shell: isWin, capture: true });
      return { ok: r.code === 0, detail: lastLine(r.out.split("\n").filter((l) => l.includes("catalog")).join("\n")) };
    });
    step("playwright", () => {
      const r = sh("npx", ["playwright", "test", "--workers=1", "--reporter=line"], { cwd: SITE, shell: isWin, capture: true });
      process.stdout.write(tail(r.out, 8) + "\n");
      const m = /(\d+) passed/.exec(r.out);
      if (m) tests.total += +m[1];
      return { ok: r.code === 0, detail: m ? `${m[1]} passed (axe WCAG 2.2 AA light + dark)` : "" };
    });
    step("lighthouse", () => {
      const r = sh("node", ["tools/lighthouse.mjs"], { capture: true });
      process.stdout.write(r.out);
      return { ok: r.code === 0, detail: lastLine(r.out) };
    });
    return record("e2e", t0);
  },
  eval() {
    // Determinism evaluation (R5 §6): two clean builds must give identical geometry hashes and
    // byte-identical glb files; plus the full validation and the Godot import.
    const t0 = Date.now();
    const snap = () => {
      const m = JSON.parse(readFileSync(join(root, "dist", "manifest.json"), "utf8"));
      return Object.fromEntries(m.assets.map((e) => [e.id, { g: e.geometry_hash_lods.join(","), f: Object.entries(e.files).filter(([k]) => k.startsWith("glb/")).map(([, v]) => v).join(",") }]));
    };
    rmSync(join(root, "dist"), { recursive: true, force: true });
    run(["build"]);
    const first = existsSync(join(root, "dist", "manifest.json")) ? snap() : {};
    rmSync(join(root, "dist"), { recursive: true, force: true });
    run(["build"]);
    step("determinism", () => {
      const second = snap();
      const ids = Object.keys(second);
      const geo = ids.filter((k) => first[k]?.g !== second[k].g).length;
      const bytes = ids.filter((k) => first[k]?.f !== second[k].f).length;
      mkdirSync(evidenceDir, { recursive: true });
      writeFileSync(join(evidenceDir, "determinism.json"), JSON.stringify({ variants: ids.length, geometry_mismatches: geo, glb_byte_mismatches: bytes }, null, 1) + "\n");
      return { ok: geo === 0 && bytes === 0, detail: `${ids.length} variants built twice: ${geo} geometry and ${bytes} glb byte mismatches` };
    });
    run(["compose", "validate", "release"]);
    step("release-repro", () => {
      // Packing the same dist twice must give the same zip bytes (code review CR-5).
      const sums = () => readFileSync(join(root, "dist", "release", "SHA256SUMS.txt"), "utf8");
      const a = sums();
      const r = sh(py, [join(root, "tools", "release.py")], { capture: true });
      const same = r.code === 0 && sums() === a;
      return { ok: same, detail: same ? "release zips byte-identical when packed twice" : "release zips differ between two packs" };
    });
    run(["godot"]);
    return record("eval", t0);
  },
  report() { return sh("node", ["scripts/devlog-report.mjs"]).code; },
  deploy() { return sh("node", ["scripts/deploy.mjs"]).code; },
  clean() { for (const d of ["dist", "site/dist", "site/public/assets"]) rmSync(join(root, d), { recursive: true, force: true }); return 0; },
};

const target = process.argv[2] ?? "ci";
if (!targets[target]) { console.error(`unknown target '${target}'. Targets: ${Object.keys(targets).join(", ")}`); process.exit(2); }
process.exit(targets[target]());
