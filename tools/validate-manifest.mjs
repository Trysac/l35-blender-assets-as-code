#!/usr/bin/env node
// Validates portfolio.yaml against the Hub schema of the platform checkout (../00-portfolio-platform/schema).
import { createRequire } from "node:module";
import { readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(join(root, "site", "package.json"));
const YAML = require("yaml");
const Ajv2020 = require("ajv/dist/2020").default;
const addFormats = (() => { try { return require("ajv-formats"); } catch { return null; } })();
const dir = process.env.PLATFORM_DIR ?? join(root, "..", "00-portfolio-platform", "schema");
if (!existsSync(join(dir, "portfolio.schema.json"))) {
  console.error(`schema not found in ${dir} (clone Trysac/00-portfolio-platform next to this repo or set PLATFORM_DIR)`);
  process.exit(2);
}
const ajv = new Ajv2020({ allErrors: true, strict: false, validateFormats: false });
addFormats?.(ajv);
for (const f of ["mesh.schema.json", "evidence.schema.json"]) ajv.addSchema(JSON.parse(readFileSync(join(dir, f), "utf8")), f);
const validate = ajv.compile(JSON.parse(readFileSync(join(dir, "portfolio.schema.json"), "utf8")));
const doc = YAML.parse(readFileSync(join(root, "portfolio.yaml"), "utf8"));
const ok = validate(doc);
const words = doc.tagline.trim().split(/\s+/).length;
if (!ok) console.error(ajv.errorsText(validate.errors, { separator: "\n" }));
if (words > 12) console.error(`tagline has ${words} words (max 12)`);
console.log(ok && words <= 12 ? "portfolio.yaml: valid" : "portfolio.yaml: INVALID");
process.exit(ok && words <= 12 ? 0 : 1);
