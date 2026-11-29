import { defineConfig, devices } from "@playwright/test";

const PORT = 8765;

export default defineConfig({
  testDir: "tests/e2e",
  testMatch: "*.spec.js",
  fullyParallel: false,
  workers: 1,
  reporter: [["list"]],
  outputDir: "test-results",
  use: { baseURL: `http://127.0.0.1:${PORT}`, locale: "nl-NL", ...devices["Desktop Chrome"] },
  webServer: {
    command:
      "rm -rf data/e2e && uv run manage.py migrate -v0 && uv run manage.py shell < tests/e2e/seed.py && " +
      `uv run manage.py runserver 127.0.0.1:${PORT} --noreload`,
    url: `http://127.0.0.1:${PORT}/healthz`,
    reuseExistingServer: false,
    timeout: 60_000,
    env: { TYPGEIT_DEBUG: "1", TYPGEIT_DATA_DIR: "data/e2e" },
  },
});
