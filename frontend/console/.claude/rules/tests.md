# Tests

## Which test to write

- A **component test** renders one screen or one component in a real browser, with Vitest. It needs nothing running,
  so it is the default choice. It sits next to the file it tests and takes its name: `index.tsx` gives
  `index.test.tsx`. Keep `.test.` in the name, because the router plugin skips such a file under `src/routes`.
- An **end-to-end test** drives the running console front-end against the real Control API, with Playwright. Write
  one for a path that a user must be able to complete, across the console front-end and the API. Keep them few,
  because they need the services. It sits in `e2e/` and is named after what the user sees: `home.spec.ts`. It fakes
  nothing.
- A component test never reaches an API: MSW answers in its place. See "The answers of the APIs" below.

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

- Render a screen with `renderApp`, from `src/testing/render-app.tsx`: `const screen = await renderApp("/")`.
  It opens the path on a router and a query client made for the test, and renders `App`, the component that
  `src/main.tsx` renders too. So a screen has the same wrapping in a test as in the app, and a test file builds
  neither of the two and adds no provider.
- What every screen needs, such as a new provider, goes in `src/app.tsx`. The app and the tests then get it
  together.
- No function renders one component outside a route yet: ask before writing such a test.
- For the rest, use Vitest's own functions: the actions of a locator such as `click` and `fill`, `userEvent` from
  `vitest/browser`, `vi.fn` and `vi.mock`. Jest and Testing Library are not installed, so their functions do not
  exist here.
- `toHaveTextContent` compares the whole text of an element. To check a part of it, use `toMatchTextContent`.
- `vi.spyOn` fails on a function imported from a module, because a real browser locks what a module exports. Use
  `vi.mock(import("./module"), { spy: true })` instead: it records the calls, and the real code still runs.
- A component test does not go through `index.html` and `src/main.tsx`. So `src/testing/vitest.setup.ts` loads the
  DSFR's styles and starts its script before each test file, and `vite.config.ts` gives the page the size of a desktop
  screen. The setup file also starts MSW.
- The router shows a page a moment after `renderApp` returns. An action of a locator, such as `click`, waits for
  its element. `userEvent.tab()` and `userEvent.keyboard()` wait for nothing, so wait for an element of the page
  before them: `await expect.element(screen.getByRole("main")).toBeVisible()`. Otherwise, the test passes on one run
  and fails on the next.

## The answers of the APIs

MSW (Mock Service Worker) catches the requests of the page in the browser, and answers in place of the APIs. So the
screen runs its real code, and no back end runs. A handler is MSW's word for a function that answers a request.

- `src/testing/api-handlers.ts` holds the success answer of each route. When a screen calls a new route, add its
  handler there.
- A test that needs another answer, such as an error, adds its own handler. It takes over for that test only, because
  `src/testing/vitest.setup.ts` removes it afterward:

  ```tsx
  import { http, HttpResponse } from "msw/http"
  import { network } from "virtual:msw"

  import { getStartDemoJobUrl } from "../api/generated/control-api/demo-jobs"
  import type { ErrorResponse } from "../api/generated/control-api/schemas"

  network.use(
    http.post<never, never, ErrorResponse>(getStartDemoJobUrl(), () =>
      HttpResponse.json(
        {
          error_code: "job_already_running",
          message: "A job is already running for this project.",
          request_id: null,
        },
        {
          status: 409,
        },
      ),
    ),
  )
  ```

- Take the address of a handler from the generated client, as above, and never write it by hand. The client has one
  such function per route, so the address follows the API and holds no typo. For an address with an ID, give the
  function a name after a colon, and the handler answers for every ID: `getGetProjectUrl(":projectId")`.
- Give each handler the generated type of its answer, as above. Then a handler that no longer matches the API is a type
  error.
- A call that no handler answers gets a 500, and MSW prints an error that names it. So write the success answer of a
  route before its error tests. Without it, a test that expects an error passes even when its handler has the wrong
  method, such as `http.get` for a route that takes a POST, because the 500 is an error too.
- Never check that a request was sent, or what it held. When the content of a request matters, the handler reads it and
  answers with an error if it is wrong, as the API does. The test then sees the problem on the screen.
- The docs of MSW do not match version 3.0.13 in two places. Their page about Vitest starts MSW before each test, which
  fails from the second test of a file, so ours starts once, in the setup file. And they say that the Vite plugin never
  adds MSW's script to the built app, but its `worker-only` mode does, so keep its default mode.

## Known trap

The first run after our code imports a package path for the first time can fail. Example: the first use of
`@codegouvfr/react-dsfr/Button`. The output then holds `Vite unexpectedly reloaded a test` and
`Vitest failed to find the runner`. The cause: Vite prepares each package path once and keeps the result. It meets
the new path in the middle of the run, prepares it, then loads the page again, and that stops the tests. Run the
tests a second time: they pass. A machine that has no kept result yet is not concerned, because Vite then reads
all our code before the run.
