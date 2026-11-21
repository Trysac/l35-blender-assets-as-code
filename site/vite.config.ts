import { defineConfig } from "vitest/config";

export default defineConfig({
  base: "./",
  build: { target: "es2022", assetsInlineLimit: 0, chunkSizeWarningLimit: 1200 },
  server: { host: "127.0.0.1", port: 23500, strictPort: true },
  test: { include: ["tests/**/*.test.ts"], environment: "node", maxWorkers: 2 },
});
