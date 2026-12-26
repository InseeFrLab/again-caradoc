# Back-end tests

The tools are pytest, AnyIO's pytest plugin, which runs the async tests, and httpx2, which calls an API without a
server. Their settings are in the root `pyproject.toml`. This file holds only what no tool checks. The tests of the
console front-end have their own rules, under `frontend/console/`.

## What to test

- Check every change before saying it is done: run the code and see the result. A temporary test file in the
  `tests/` folder of the package is a good way, because it gets the fixtures there. Delete it before the end.
- Keep a test only for what is critical, because the application still changes a lot, and a kept test must be
  changed with it. The other lines of this section are about the tests that are kept.
- Test what is critical: a rule that costs a lot when it breaks. Examples: an access check, the shape of an error,
  what the chat may read, the status a job ends with. Do not keep a test for every function and do not aim for a
  coverage number, because each test costs time and tokens to write, to read and to run.
- A test checks what the caller relies on, not how the code does it. Example: for an API, the status code, the
  `error_code` and the `details`. Not a `message` or a text that a library writes, because both can change.
- A change to critical behaviour comes with its test, in the same change. After a change to code that has tests, run
  them.
- Prove a new test: break the code on purpose, see the test fail, then put the code back. Otherwise, a test that can
  never fail goes unnoticed.
- Never make a run pass by weakening a test, skipping it or marking it `xfail`.

## Where a test goes

- A package keeps its tests in `tests/`, next to `src/`. A test file sits at the same path as the module it tests,
  with the prefix `test_`. Example: `src/control_api/routes/health.py` is tested in `tests/routes/test_health.py`.
- A test file never imports another test file or a `conftest.py`. pytest imports the test files in its `importlib`
  mode. There, a file of a tests folder has no name that an absolute import can use, and `python.md` asks for
  absolute imports. What several tests of a package share is a fixture. In that mode, a test folder also needs no
  `__init__.py`, so it has none.
- A fixture goes in the nearest place that covers the tests using it: the test file, then the `tests/conftest.py` of
  the package.
- `backend/conftest.py` covers every package, so it holds only what every package uses, such as `anyio_backend`. A
  fixture for one technology never goes there.
- What the tests of several packages share, but not all of them, is a function of the `caradoc-testing` library, in
  `backend/libs/`. The library has one module per technology, so a package imports only the module it needs. Each
  package calls the function from a fixture of its own. Example: `open_api_client`, in `caradoc_testing.api`, opens
  the client, and the `api_client` fixture of each package calls it.
- A package that uses `caradoc-testing` names it in its own `dev` dependency group. The tools of one technology, such
  as httpx2, are dependencies of the library. The tools that every package uses, such as pytest, stay in the root
  `dev` group.
- `caradoc-testing` holds no test. It never enters an image, because `.dockerignore` leaves it out. It never enters a
  development container either, because the watch rules of `infra/compose.yaml` skip it.

## Running the tests

- `make test` runs every test that needs nothing running. So a test there uses no network, no database and no other
  service.
- For one file, run `uv run --all-packages pytest <path>`. For one test, add `-k <part of its name>`. Keep
  `--all-packages`, because it installs our own packages when they are missing.

## Writing a test

- The name of a test tells the case and the expected result:
  `test_unknown_route_answers_404_with_the_http_error_code`.
- A test has three parts, in this order, with a blank line between them: prepare, do one action, check the result.
  pytest calls them arrange, act and assert. One test covers one behaviour.
- A test file with several parts, such as test routes, fixtures and tests, separates them with the section banners
  that the root `Makefile` uses, so a part is found fast.
- A test is `async def` when it awaits something, and `def` otherwise. It takes no marker, because AnyIO's plugin
  runs every async test and fixture.
- An API test calls the application through the `api_client` fixture, never through `TestClient`. `TestClient` runs the
  application in a second thread, with an event loop of its own. So an async object made by a fixture, such as a
  connection pool, belongs to another event loop than the application, and can fail when the application uses it.
- A package that tests an application defines the `api_client` fixture in its `tests/conftest.py`, with
  `open_api_client`. That fixture calls the application of the `app` fixture. So the package, or a test file,
  defines its own `app` fixture.
- A route made for a test is named after what it does in the test: `/raise-unexpected-error`, not `/bug`. A model
  made for a test takes its words from our app: `Project` and `Source`, not `Person` and `Address`.
- The `api_client` fixture raises an unhandled exception again in the test. To read the 500 answer instead, a test
  builds its own client with `raise_app_exceptions=False`.
- A fixture that must undo something uses `yield`, with the undo after it. It makes one change only, so a failure in
  a second change cannot leave the first one in place.
- A fixture keeps the default scope, `function`, so each test starts from a clean state. A wider scope is only for
  an object that is slow to build and that no test changes. An async fixture with a wider scope also makes the tests
  share one event loop: the docstring of `anyio_backend`, in `backend/conftest.py`, explains it.

## Not set up yet

Ask before building any of these.

- **Database tests.** They need a real PostgreSQL, and follow the tests rule of `database.md`. How that PostgreSQL
  is started is not decided.
- **Temporal tests.** They follow the "Tests" part of `temporal.md`. Temporal's time-skipping test server is a
  program that the SDK downloads at its first use, so the download must work behind a proxy, and it does not run on
  Linux on ARM. Temporal's docs put `@pytest.mark.asyncio` on async tests. That marker belongs to another plugin, so
  leave it out.
- **Startup and shutdown code.** No API has any yet. The first shared object, such as a connection pool, will be a
  FastAPI lifespan dependency: `Depends(..., scope="lifespan")`. The `api_client` fixture already runs the startup and
  the shutdown. A test replaces such a dependency through `app.dependency_overrides`, set in the `app` fixture, so
  before the startup. How the settings reach a lifespan dependency is not decided.
- **Tests of a stream.** The `api_client` fixture gets a streamed answer only when the stream has ended, because
  httpx2 waits for the application to finish. So a test can check the events of a finished stream, such as its final
  `error` event. It cannot check the events one by one, a stream that never ends, or a client that leaves in the
  middle. `TestClient` gets the events as they come, but it runs the application in another event loop. Which of the
  two such a test uses is not decided.
- **Left out on purpose.** Coverage, parallel runs and a mock library. To replace a value for one test, pytest's
  `monkeypatch` fixture is enough: it puts the value back after the test.
