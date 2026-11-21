import { defineConfig } from "@playwright/test";

// One worker, one browser. Preview server on 127.0.0.1:23501 (port block 235xx of L35).
export default defineConfig({
  testDir: "e2e",
  workers: 1,
  reporter: [["line"]],
  use: { baseURL: "http://127.0.0.1:23501/" },
  projects: [{ name: "chromium", use: { browserName: "chromium" } }],
  webServer: { command: "npx vite preview --host 127.0.0.1 --port 23501 --strictPort", url: "http://127.0.0.1:23501/", reuseExistingServer: false, timeout: 60_000 },
});
