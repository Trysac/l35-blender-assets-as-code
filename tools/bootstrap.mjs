#!/usr/bin/env node
// Installs the pinned, checksum-verified toolchains into .tools/ (nothing global).
// Usage: node tools/bootstrap.mjs [blender]   (default: all)
// Pinned for windows-x64 (the portfolio laptops). On Linux/macOS use the system
// toolchains documented in docs/toolchain.md; the script then only reports what is found.
import { createHash } from "node:crypto";
import { createWriteStream, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync, renameSync, readdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const tools = join(root, ".tools");
const dl = join(tools, "_downloads");

export const PINS = {
  blender: {
    version: "4.5.16",
    url: "https://download.blender.org/release/Blender4.5/blender-4.5.16-windows-x64.zip",
    algo: "sha256",
    hash: "e258e90a1ebc14798ad65b3426bc5f11f5e0e013541c61cc7c3ee9bbf4ca0ce6",
    strip: true,
  },
  godot: {
    // Engine smoke test of the Godot package (R5 §6): headless import of the sample scenes.
    version: "4.7.2",
    url: "https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_win64.exe.zip",
    algo: "sha512",
    hash: "83decd58fdf67b9d657958a1ae6bf1929c20785315a81effe245874cdc57acb709bf868e00778a96984338c1b29dafdb453c6847747694621c6ecf5da2259993",
    strip: false,
  },
};

async function download(url, file) {
  const res = await fetch(url, { redirect: "follow" });
  if (!res.ok) throw new Error(`download failed ${res.status} ${url}`);
  await pipeline(Readable.fromWeb(res.body), createWriteStream(file));
}

function digest(file, algo) {
  return createHash(algo).update(readFileSync(file)).digest("hex");
}

async function install(name) {
  const pin = PINS[name];
  const dest = join(tools, name);
  const stamp = join(dest, ".version");
  if (existsSync(stamp) && readFileSync(stamp, "utf8").trim() === pin.version) {
    console.log(`${name} ${pin.version}: already installed`);
    return;
  }
  if (process.platform !== "win32") {
    console.log(`${name}: pinned archive is windows-x64 only; use the system toolchain (docs/toolchain.md)`);
    return;
  }
  mkdirSync(dl, { recursive: true });
  const file = join(dl, pin.url.split("/").pop());
  if (!existsSync(file)) {
    console.log(`${name}: downloading ${pin.url}`);
    await download(pin.url, file);
  }
  const got = digest(file, pin.algo);
  if (got !== pin.hash) {
    rmSync(file, { force: true });
    throw new Error(`${name}: ${pin.algo} mismatch\n  expected ${pin.hash}\n  got      ${got}`);
  }
  rmSync(dest, { recursive: true, force: true });
  const tmp = dest + ".tmp";
  rmSync(tmp, { recursive: true, force: true });
  mkdirSync(tmp, { recursive: true });
  execFileSync(process.platform === "win32" ? join(process.env.SystemRoot || "C:\\Windows", "System32", "tar.exe") : "tar", ["-xf", file, "-C", tmp], { stdio: "inherit" });
  let src = tmp;
  if (pin.strip) {
    const entries = readdirSync(tmp);
    if (entries.length === 1) src = join(tmp, entries[0]);
  }
  renameSync(src, dest);
  rmSync(tmp, { recursive: true, force: true });
  writeFileSync(stamp, pin.version + "\n");
  console.log(`${name} ${pin.version}: installed in .tools/${name}`);
}

const wanted = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(PINS);
for (const n of wanted) {
  if (!PINS[n]) { console.error(`unknown tool ${n}`); process.exit(2); }
  await install(n);
}
