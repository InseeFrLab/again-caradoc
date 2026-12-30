import babel from "@rolldown/plugin-babel"
import { tanstackRouter } from "@tanstack/router-plugin/vite"
import react, { reactCompilerPreset } from "@vitejs/plugin-react"
import { playwright } from "@vitest/browser-playwright"
import { msw } from "msw/vite"
import { defineConfig, configDefaults } from "vitest/config"

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    // Please make sure that '@tanstack/router-plugin' is passed before '@vitejs/plugin-react'
    tanstackRouter({
      target: "react",
      autoCodeSplitting: true,
      // Must match what Oxfmt writes (see '.oxfmtrc.jsonc'), so a new route file passes the format check.
      quoteStyle: "double",
      // A test file sits next to the route file it tests. Without this, the plugin takes it for a route.
      routeFileIgnorePattern: "\\.test\\.",
    }),
    react(),
    babel({ presets: [reactCompilerPreset()] }),
    // MSW answers in place of the APIs in the component tests. This plugin gives the test page MSW's script, which
    // catches the requests. The built app holds nothing of MSW, because only the tests import it.
    msw(),
  ],
  server: {
    // A port of our own, not Vite's default 5173, which any other Vite project on the machine also asks for.
    port: 5180,
    // If the port is taken, the dev server stops with an error. Without this, it would move to the next port, and the
    // address of the console would change.
    strictPort: true,
    // In development, the dev server passes the calls to an API on to that API. So the browser talks to one address,
    // as in production, where the ingress does this routing, and no API needs CORS. One entry per API.
    proxy: {
      // The Control API, on the port that 'infra/compose.yaml' publishes. The key ends with a slash: without it,
      // any path that starts with the same letters would match, such as '/v1/controls'.
      "/v1/control/": "http://localhost:8000",
    },
  },
  // The component tests. Vitest runs them in a real browser, the one of Playwright.
  test: {
    // The files under 'e2e' are end-to-end tests, which Playwright runs.
    exclude: [...configDefaults.exclude, "e2e/**"],
    // Runs before each test file: it loads the DSFR's styles and starts its script, as the app does. It also starts
    // MSW.
    setupFiles: ["./src/testing/vitest.setup.ts"],
    // Before each test, Vitest puts back what an earlier test replaced with 'vi.spyOn', so a fake cannot leak into
    // the next test.
    restoreMocks: true,
    browser: {
      enabled: true,
      // The browser shows no window.
      headless: true,
      provider: playwright(),
      instances: [
        {
          browser: "chromium",
        },
      ],
      // The size of the page in a test: the one of a desktop screen, which the end-to-end tests use too. Vitest's
      // default is the size of a phone, where the DSFR folds the header into a menu.
      viewport: {
        width: 1280,
        height: 720,
      },
    },
  },
})
