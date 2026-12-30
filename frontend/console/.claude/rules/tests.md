# Tests

## Which test to write

- A **component test** renders one screen or one component in a real browser, with Vitest. It needs nothing running,
  so it is the default choice. It sits next to the file it tests and takes its name: `index.tsx` gives
  `index.test.tsx`. Keep `.test.` in the name, because the router plugin skips such a file under `src/routes`.
- An **end-to-end test** drives the running console front-end against the real Control API, with Playwright. Write
  one for a path that a user must be able to complete, across the console front-end and the API. Keep them few,
  because they need the services. It sits in `e2e/` and is named after what the user sees: `home.spec.ts`. It fakes
  nothing.
- No test fakes the API yet. The direction is MSW (Mock Service Worker), a library that answers a request in place
  of the API, but it is not installed. The first screen that calls the API confirms it against the docs of Vitest
  and TanStack Query: ask before writing such a fake.

## Writing a test

These rules come from the docs of Vitest and Playwright, and apply to both kinds of test.

- Test what a user sees and does, never the inside of the code: a state variable, a function that was called, a CSS
  class. Otherwise, the test breaks at each refactor, although the screen still works.
- Find an element the way a user does: by its role and its name with `getByRole`, then by its label or its text. A
  CSS selector or `getByTestId` is the last choice.
- An assertion checks a real value: a text on the screen, a button that is disabled. `toBeDefined()` passes for
  almost anything, so it proves nothing.
- An assertion on the page waits until the page is ready: `await expect.element(locator)` in a component test,
  `await expect(locator)` in an end-to-end test. Never read the page first, as in
  `expect(await locator.isVisible()).toBe(true)`, because that reads once and does not wait. Never wait a fixed time
  either.
- A fake (a mock) is code that replaces a real part during a test. Use as few as possible, so the test runs the real
  code of the screen. A test that fakes a part, then only checks that the fake was called, tests the fake.
- Cover the hard cases, not only the success: an empty list, a loading state, an error, a wrong input.
- A test name is short and says the behavior: `shows an error for an invalid email`.
- A test relies on no other test: it prepares what it needs itself.

These points apply to component tests only:

- Render a screen with `renderRoute`, from `src/testing/render-route.tsx`: `const screen = await renderRoute("/")`.
  It opens the path on a router made for the test, and renders `App`, the component that `src/main.tsx` renders
  too. So a screen has the same wrapping in a test as in the app, and a test file builds no router and adds no
  provider.
- What every screen needs, such as a new provider, goes in `src/app.tsx`. The app and the tests then get it
  together.
- No function renders one component outside a route yet: ask before writing such a test.
- For the rest, use Vitest's own functions: the actions of a locator such as `click` and `fill`, `userEvent` from
  `vitest/browser`, `vi.fn` and `vi.mock`. Jest and Testing Library are not installed, so their functions do not
  exist here.
- `vi.spyOn` fails on a function imported from a module, because a real browser locks what a module exports. Use
  `vi.mock(import("./module"), { spy: true })` instead: it records the calls, and the real code still runs.
- A component test does not go through `index.html` and `src/main.tsx`. So `src/vitest.setup.ts` loads the DSFR's
  styles and starts its script before each test file, and `vite.config.ts` gives the page the size of a desktop
  screen.
- The router shows a page a moment after `renderRoute` returns. An action of a locator, such as `click`, waits for
  its element. `userEvent.tab()` and `userEvent.keyboard()` wait for nothing, so wait for an element of the page
  before them: `await expect.element(screen.getByRole("main")).toBeVisible()`. Otherwise, the test passes on one run
  and fails on the next.

## Known trap

The first run after our code imports a package path for the first time can fail. Example: the first use of
`@codegouvfr/react-dsfr/Button`. The output then holds `Vite unexpectedly reloaded a test` and
`Vitest failed to find the runner`. The cause: Vite prepares each package path once and keeps the result. It meets
the new path in the middle of the run, prepares it, then loads the page again, and that stops the tests. Run the
tests a second time: they pass. A machine that has no kept result yet is not concerned, because Vite then reads
all our code before the run.
