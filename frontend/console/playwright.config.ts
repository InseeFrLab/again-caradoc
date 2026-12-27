import { defineConfig, devices } from "@playwright/test"

// The end-to-end tests: Playwright drives a real browser against the running console and the real Control API.
export default defineConfig({
  testDir: "./e2e",
  use: {
    // The address of the console's dev server, so a test opens a page by its path alone.
    baseURL: "http://localhost:5180",
  },
  projects: [
    {
      name: "chromium",
      use: {
        ...devices["Desktop Chrome"],
      },
    },
  ],
  // What must run before the tests. Playwright checks each address. If it answers, Playwright uses what already runs
  // and leaves it running. Otherwise, it starts the command, and stops it after the tests.
  webServer: [
    {
      name: "services",
      command: "make start-services",
      // The repo root, where the Makefile is.
      cwd: "../..",
      url: "http://localhost:8000/health",
      reuseExistingServer: true,
      // Without this, Playwright kills the command at once, and the containers keep running.
      gracefulShutdown: {
        signal: "SIGTERM",
        timeout: 30_000,
      },
      // The first start builds the image, which takes longer than the default minute.
      timeout: 180_000,
    },
    {
      name: "console",
      command: "bun run dev",
      url: "http://localhost:5180",
      reuseExistingServer: true,
    },
  ],
})
