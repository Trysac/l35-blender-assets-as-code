#!/usr/bin/env node
// Khronos glTF validator over every .glb of a folder (R5 §6: 0 errors, 0 warnings).
// Usage: node tools/gltf-validate.mjs <dir>   (gltf-validator comes from site/node_modules)
import { createRequire } from "node:module";
import { readFileSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(join(root, "site", "package.json"));
const validator = require("gltf-validator");
const dir = process.argv[2] ?? join(root, "dist", "glb");
const files = readdirSync(dir).filter((f) => f.endsWith(".glb")).sort();
let errors = 0, warnings = 0, infos = 0;
const worst = [];
for (const f of files) {
  const report = await validator.validateBytes(new Uint8Array(readFileSync(join(dir, f))), { maxIssues: 50, writeTimestamp: false });
  const i = report.issues;
  errors += i.numErrors;
  warnings += i.numWarnings;
  infos += i.numInfos;
  if (i.numErrors || i.numWarnings) worst.push(`${f}: ${i.messages.filter((m) => m.severity <= 1).slice(0, 2).map((m) => `${m.code} ${m.pointer ?? ""}`).join("; ")}`);
}
for (const w of worst.slice(0, 10)) console.log("  " + w);
console.log(`gltf-validator ${validator.version()}: ${files.length} files, ${errors} errors, ${warnings} warnings, ${infos} infos`);
process.exit(errors || warnings ? 1 : 0);
