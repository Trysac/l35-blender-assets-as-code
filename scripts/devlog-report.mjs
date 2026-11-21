#!/usr/bin/env node
// Aggregates devlog/*.jsonl (devlog.v1) into docs/development-report.md with simple SVG charts
// in docs/img/devlog-*.svg (protocol §4.3). No dependencies, no external services.
import { readFileSync, writeFileSync, existsSync, mkdirSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const jl = (f) => (existsSync(join(root, "devlog", f)) ? readFileSync(join(root, "devlog", f), "utf8").split("\n").filter((l) => l.trim()).map((l) => JSON.parse(l)) : []);
const sessions = jl("sessions.jsonl");
const errors = jl("errors.jsonl");
const phases = jl("phases.jsonl");
const ci = jl("ci.jsonl");
const sum = (a, f) => a.reduce((n, x) => n + (f(x) ?? 0), 0);
const fmt = (n, d = 0) => (n === null || n === undefined || Number.isNaN(n) ? "n/a" : Number(n).toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: d }));
const countBy = (a, k) => a.reduce((m, x) => ((m[x[k]] = (m[x[k]] ?? 0) + 1), m), {});

const minutes = sum(sessions, (s) => s.minutes);
const tok = { input: sum(sessions, (s) => s.tokens?.input), output: sum(sessions, (s) => s.tokens?.output), cache_creation: sum(sessions, (s) => s.tokens?.cache_creation), cache_read: sum(sessions, (s) => s.tokens?.cache_read) };
const cost = sum(sessions, (s) => s.cost_usd);
const measured = sessions.filter((s) => s.token_source === "ccusage").length;
const byCat = countBy(errors, "category");
const byDet = countBy(errors, "detected_by");
const fixMean = errors.length ? sum(errors, (e) => e.minutes_to_fix) / errors.length : 0;
const recurrences = errors.filter((e) => e.recurrence_of).length;
const ciRuns = ci.filter((c) => c.target === "ci");
const firstGreen = (() => {
  // A "first attempt" is a ci run on a sha that had no earlier ci run.
  const seen = new Set();
  let first = 0, ok = 0;
  for (const c of ciRuns) {
    if (seen.has(c.sha)) continue;
    seen.add(c.sha); first++;
    if (c.conclusion === "success") ok++;
  }
  return first ? (100 * ok) / first : null;
})();

let adrs = [];
try { adrs = readdirSync(join(root, "docs", "adr")).filter((f) => /^\d{4}-/.test(f)); } catch { /* none */ }
const revisable = adrs.filter((f) => readFileSync(join(root, "docs", "adr", f), "utf8").includes("revisable-por-miguel"));
const needs = (() => {
  const dir = join(root, "odd", "tasks");
  if (!existsSync(dir)) return { open: 0, closed: 0 };
  let open = 0, closed = 0;
  for (const f of readdirSync(dir)) {
    for (const line of readFileSync(join(dir, f), "utf8").split("\n")) {
      const cells = line.split("|").map((c) => c.trim());
      if (cells.length < 7 || !/^T\w+/.test(cells[1] ?? "")) continue;
      if ((cells[3 + 2] ?? "").startsWith("needs-miguel")) open++;
      else if (cells[4] === "user" && (cells[5] ?? "").startsWith("done")) closed++;
    }
  }
  return { open, closed };
})();

// ------------------------------------------------------------------ charts
const img = join(root, "docs", "img");
mkdirSync(img, { recursive: true });
function bars(file, title, data) {
  const entries = Object.entries(data).sort((a, b) => b[1] - a[1]);
  const W = 560, rowH = 24, H = 40 + entries.length * rowH;
  const max = Math.max(1, ...entries.map((e) => e[1]));
  const rows = entries.map(([k, v], i) => {
    const y = 30 + i * rowH, w = Math.round((380 * v) / max);
    return `<text x="150" y="${y + 15}" text-anchor="end" font-size="12" fill="#545a66">${k}</text><rect x="158" y="${y + 3}" width="${w}" height="16" rx="3" fill="#b07400"/><text x="${164 + w}" y="${y + 15}" font-size="12" fill="#1b1d22">${v}</text>`;
  }).join("");
  writeFileSync(join(img, file), `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="system-ui,sans-serif"><rect width="100%" height="100%" fill="#ffffff"/><text x="12" y="20" font-size="14" font-weight="600" fill="#1b1d22">${title}</text>${rows}</svg>\n`);
}
function timeline(file, title, runs) {
  const W = 560, H = 120, n = Math.max(1, runs.length), step = Math.min(24, (W - 40) / n);
  const maxT = Math.max(1, ...runs.map((r) => r.tests_total ?? 0));
  const dots = runs.map((r, i) => {
    const x = 20 + i * step + step / 2, h = Math.round((60 * (r.tests_total ?? 0)) / maxT);
    return `<rect x="${x - step * 0.35}" y="${95 - h}" width="${step * 0.7}" height="${h}" fill="${r.conclusion === "success" ? "#1f7a4d" : "#b3261e"}" opacity="0.85"><title>${r.at} ${r.target} ${r.conclusion} ${r.tests_total} tests</title></rect>`;
  }).join("");
  writeFileSync(join(img, file), `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="system-ui,sans-serif"><rect width="100%" height="100%" fill="#ffffff"/><text x="12" y="20" font-size="14" font-weight="600" fill="#1b1d22">${title}</text>${dots}<line x1="16" y1="96" x2="${W - 16}" y2="96" stroke="#d4d0c6"/><text x="12" y="113" font-size="11" fill="#545a66">bar height = tests run · green = success · red = failure</text></svg>\n`);
}
bars("devlog-errors-by-category.svg", "Errors and rework by category", byCat);
bars("devlog-errors-by-detector.svg", "Who detected them", byDet);
timeline("devlog-ci-timeline.svg", "Local validations (make ci / e2e / eval)", ci);

// ------------------------------------------------------------------ per phase
const phaseRows = phases.map((p) => `| ${p.phase} | ${fmt(p.minutes)} | ${p.sessions ?? ""} | ${fmt(p.tokens_total)} | ${fmt(p.cost_usd, 2)} | ${p.errors ?? ""} | ${p.tests_total ?? ""} | ${p.coverage_pct ?? ""} | ${p.exit_criteria} |`).join("\n");
const errRows = errors.map((e) => `| ${e.id} | ${e.phase} | ${e.category} | ${e.detected_by} | ${e.symptom.replace(/\|/g, "\\|").slice(0, 110)} | ${e.minutes_to_fix} |`).join("\n");
const lastCi = ci.at(-1);

const md = `# Development report — Trysac Low-Poly Sampler (L35)

*Generated by \`scripts/devlog-report.mjs\` from \`devlog/\` on ${new Date(Date.now() - 5 * 3600e3).toISOString().slice(0, 16).replace("T", " ")} (-05:00). Do not edit by hand.*

## Totals
| Metric | Value |
|---|---|
| Wall-clock working time | ${fmt(minutes / 60, 1)} h over ${sessions.length} session(s) |
| Tokens (input / output / cache write / cache read) | ${fmt(tok.input)} / ${fmt(tok.output)} / ${fmt(tok.cache_creation)} / ${fmt(tok.cache_read)} |
| Cost, API-equivalent | USD ${fmt(cost, 2)} (${measured}/${sessions.length} sessions measured with ccusage) |
| Errors and rework logged | ${errors.length} (mean time to fix ${fmt(fixMean, 1)} min, ${recurrences} recurrences) |
| Local validations | ${ci.length} runs (${ciRuns.length} \`make ci\`), first-attempt green rate ${firstGreen === null ? "n/a" : fmt(firstGreen, 0) + " %"} |
| Last validation | ${lastCi ? `${lastCi.target} ${lastCi.conclusion} on ${lastCi.sha} — ${lastCi.tests_total} tests` : "n/a"} |
| ADRs | ${adrs.length} (${revisable.length} marked revisable-por-miguel) |
| needs-miguel | ${needs.open} open, ${needs.closed} closed |

## By phase
| Phase | Minutes | Sessions | Tokens | USD | Errors | Tests | Coverage % | Exit criteria |
|---|---|---|---|---|---|---|---|---|
${phaseRows || "| — | | | | | | | | |"}

## Errors
![errors by category](img/devlog-errors-by-category.svg)
![errors by detector](img/devlog-errors-by-detector.svg)

| ID | Phase | Category | Detected by | Symptom | Min |
|---|---|---|---|---|---|
${errRows}

## Validations over time
![ci timeline](img/devlog-ci-timeline.svg)

## What worked and what we would improve in the process
- **Spec before code paid off.** Writing \`the generator contract (R5 §3)\` draw by draw before either
  implementation made the C++ side buildable by an independent agent from text alone; every
  crossdiff disagreement could be classified as code or spec in minutes.
- **Golden + crossdiff + properties are complementary.** Golden cases pin exact bytes, properties
  pin meaning (spanning trees, reachability, socket rules), crossdiff explores the space neither
  covers — including hostile input.
- **Project-local toolchains made a bare laptop productive** in ~10 minutes without touching the
  machine; the same script reproduces them elsewhere.
- **Improve:** edits through nested shell quoting corrupted escapes twice (see errors); use the
  editor tool or byte-exact scripts for source edits. Fix newline policy (LF) in CLI output and
  generated files from the first commit.
- **Improve:** the multi-OS × multi-compiler matrix and sanitizers need Linux; plan a short
  Docker/Linux window per release (\`odd/tasks/docker-phase.md\`).
`;
writeFileSync(join(root, "docs", "development-report.md"), md);
console.log(`docs/development-report.md: ${sessions.length} sessions, ${errors.length} errors, ${ci.length} validations`);
