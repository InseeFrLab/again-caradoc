# Setup

Run every command from the repo root.

The page follows the order of a first setup: install, then run, then check. The last part sets up the coding
assistance, which is done once for the repo, not once per clone.

## Install

`make install` runs the four commands of this part, in this order.

### Python packages

- Source: https://docs.astral.sh/uv/concepts/projects/sync/
- Gives: the packages of every workspace member, with the dev tools: Ruff, ty, pre-commit and pytest. The back-end
  tests also use AnyIO, which runs the async tests. One member, `caradoc-testing`, holds the helpers of those tests.
  It brings httpx2, which calls an API without a server, and asgi-lifespan, which runs the startup and shutdown code
  of an API in a test.
- Needs: uv.

```bash
uv sync --all-packages
```

- Writes: the root `.venv/`. Git ignores that folder, so each clone runs the command.

### Console front-end packages

- Source: https://bun.com/docs/pm/cli/install
- Gives: the packages of the console front-end, with its tools: Vite, TypeScript, Oxlint, Oxfmt, orval, Vitest, MSW
  and Playwright.
- Needs: bun, and Node.js 22 from 22.19, Node.js 24, or Node.js 26 or later. orval sets the limit on Node.js 22, and
  Vitest sets the others: they are the strictest of the console front-end's tools.

```bash
bun install --cwd frontend/console
```

- Writes: `frontend/console/node_modules/`. Git ignores that folder, so each clone runs the command.

### Test browser

- Source: https://playwright.dev/docs/browsers
- Gives: the Chromium that the tests of the console front-end drive. Playwright does not use the Chrome of the
  machine: it downloads its own build, the same for every developer.
- Needs: the packages of the console front-end (`bun install --cwd frontend/console`).

```bash
bun run --cwd frontend/console playwright install chromium
```

- Then: on Linux, the browser also needs system libraries, which this command does not install. On Debian or Ubuntu,
  run `bun run --cwd frontend/console playwright install-deps chromium` once. It asks for administrator rights, and
  it knows no other Linux. macOS needs nothing more.
- Behind a proxy: see [Behind a proxy](#behind-a-proxy).
- Writes: a folder that all projects share, of about 590 MB: `~/Library/Caches/ms-playwright` on macOS,
  `~/.cache/ms-playwright` on Linux. So each machine runs the command once, then again only when Playwright is
  updated.

### Git hooks

- Source: https://pre-commit.com/#3-install-the-git-hook-scripts
- Gives: the checks of `.pre-commit-config.yaml` run on every commit, on the Python code and on the console
  front-end.
- Needs: the dev tools installed (`uv sync --all-packages`) and the packages of the console front-end
  (`bun install --cwd frontend/console`).

```bash
uv run pre-commit install
```

- Writes: `.git/hooks/pre-commit`. Git does not version that file, so each clone runs the command once.

## Run

### Local development

- Gives: the services running in containers, and the console front-end on http://localhost:5180, served by Vite's
  dev server on the machine. A service restarts when its code changes, and a page of the console front-end updates
  when its code changes.
- Needs: Docker with Compose, or Podman with `docker-compose`, which `podman compose` runs. Also the packages of the
  console front-end (`bun install --cwd frontend/console`).

```bash
cp infra/.env.example infra/.env
make start
```

- Then: open http://localhost:5180. Ctrl+C stops everything, and `make stop-services` removes the containers. With
  Podman, add `CONTAINER_TOOL=podman` to both `make` commands. With Podman, the prompt also comes back before the
  containers have stopped: they stop a moment later.
- From an IDE: when its run button starts `make start`, no terminal takes Ctrl+C. Stop the run with the stop button of
  the IDE. `make stop-services` alone stops the services only, so the dev server would keep running.
- The services and the dev server share the terminal. To give each its own, run `make start-services` in one
  terminal and `make start-console` in another.
- The console front-end calls an API on its own address: the dev server passes every path under `/v1/control/` on
  to the Control API. So the browser needs no CORS. In production, the ingress does this routing.
- When the dev server starts, it prepares the styles of the State's design system (DSFR), with only the components
  and the icons that the code uses at that moment. So after the first use of a component or of an icon, stop
  `make start` and run it again. Otherwise, the component shows without its styles.
- Writes: `infra/.env`. Git ignores that file, so each clone runs the copy once.

### API client

- Source: https://orval.dev/docs/guides/react-query.md
- Gives: the code that the console front-end uses to call the Control API: the types, and one hook per route. orval
  generates it from the OpenAPI schema of the API, which FastAPI builds from the routes. So run the command after a
  change to a route.
- Needs: the Python packages and the packages of the console front-end. No service has to run.

```bash
make generate-api-client
```

- Then: review the changed files, and commit them with the route. The command commits nothing.
- `make check` and the git hook fail when these files no longer match the API. To run that check alone, use
  `make check-api-client`. It changes none of them.
- Writes: `frontend/console/src/api/generated/`. Never edit these files by hand, because the next run replaces them.
  Also `frontend/console/openapi/`, which holds the OpenAPI schema that orval reads. Git ignores that folder.

### Production images

- Gives: the production image of every component, named `caradoc-<component>:production`. Development does not need
  them: the command checks that they still build.
- Needs: Docker or Podman.

```bash
make build-production-images
```

- Then: with Podman, add `CONTAINER_TOOL=podman`.

### Behind a proxy

- Gives: the image builds, the containers and the download of the test browser reach the outside through the proxy.
- Needs: the address of the proxy. Without a proxy, skip this part: nothing is passed.

Set the three variables in the shell, or write them in `infra/.env`, then run `make start`:

```bash
export HTTP_PROXY=http://<proxy-host>:<port>
export HTTPS_PROXY=http://<proxy-host>:<port>
export NO_PROXY=localhost,127.0.0.1
```

- `NO_PROXY` lists the hosts to reach without the proxy.
- `make build-production-images` reads the three variables from the shell only, not from `infra/.env`.
- The download of the test browser, in `make install`, reads `HTTPS_PROXY` from the shell only too. It goes to
  `cdn.playwright.dev`. If the proxy replaces the certificates, the download fails with a certificate error. Give
  Node.js the company's certificate, then run the download again:

```bash
export NODE_EXTRA_CA_CERTS=/path/to/company-certificate.pem
```

## Check

### Checks that need nothing running

- Sources: https://docs.pytest.org/en/stable/ and https://vitest.dev/guide/browser/
- Gives: the format, lint and type checks on the Python code and on the console front-end, and the check of the
  [API client](#api-client). Then the back-end tests and the component tests of the console front-end. pytest runs the
  back-end tests. Vitest runs the component tests in a real browser, which shows no window.
- Needs: everything `make install` installs, the test browser included.

```bash
make check
```

- Then: `make test` runs the tests alone. `uv run --all-packages pytest` runs the back-end tests alone, and takes
  the path of one test file to run only that file.
- Writes: `.pytest_cache/` at the repo root, where pytest keeps the tests that failed in the last run, and
  `frontend/console/.vitest/`, which holds a screenshot of the page when a test fails. Git ignores both folders.

### End-to-end tests

- Source: https://playwright.dev/docs/test-webserver
- Gives: the end-to-end tests of the console front-end. Playwright drives a real browser against the running
  console front-end and the real Control API. It starts the services and the dev server when they do not run yet,
  then stops them. When `make start` already runs, it uses what runs and leaves it running.
- Needs: what `make start` needs, and the test browser.

```bash
make test-e2e
```

- Then: with Podman, add `CONTAINER_TOOL=podman`. After a run that started the services, their containers are
  stopped, not removed: `make stop-services` removes them.
- A test left with `test.only` makes the command fail. Otherwise, the run would say "passed" while the other tests
  never ran.
- Writes: `frontend/console/test-results/`, which holds the details of a failed test. Git ignores that folder.

## Coding assistance

### FastAPI

- Source: https://fastapi.tiangolo.com/ai-development/#install-without-prompts
- Gives: the `fastapi` skill for Claude Code. It ships inside the `fastapi` package, so it matches the installed
  version.
- Needs: a workspace member that uses FastAPI, because the last command looks for the skill in `.venv`. Here the
  member is `control-api`.

```bash
uv add --package control-api "fastapi[standard-no-fastapi-cloud-cli]"
uv sync --all-packages
uvx library-skills install --skill fastapi --yes --claude
```

- Then: delete `.agents/`, which the last command also writes for other coding tools.
- Writes: `uv.lock`, the root `.venv/`, and a link in `.claude/skills/`. Commit `uv.lock` and the link.

### Temporal

- Source: https://docs.temporal.io/with-ai
- Gives: the Temporal plugin for Claude Code, with the `temporal-developer` skill, and the `temporal-docs` MCP server,
  which searches the Temporal docs.
- Needs: nothing.

```bash
claude plugin marketplace add temporalio/claude-temporal-plugin --scope project
claude plugin install temporal@temporal-marketplace --scope project
claude mcp add --scope project --transport http temporal-docs https://temporal.mcp.kapa.ai
```

- Then: restart Claude Code, run `/mcp` and log in to `temporal-docs` with a Google or GitHub account.
- Writes: `.claude/settings.json` and `.mcp.json`. Commit them.

### Docker

- Source: https://docs.docker.com/ai/skills/install/
- Gives: Docker's plugin for Claude Code, with its skills for Dockerfiles and Compose files, and the `docker-docs` MCP
  server, which searches the Docker docs. It needs no login.
- Needs: nothing.

```bash
claude plugin marketplace add docker/skills --scope project
claude plugin install docker-skills@docker --scope project
```

- Then: restart Claude Code.
- Writes: `.claude/settings.json`. Commit it.

### TanStack

- Source: https://tanstack.com/intent/latest/docs/getting-started/quick-start-consumers
- Gives: TanStack's skills for Claude Code. They ship inside the installed TanStack packages, so they match the
  installed versions. A block in `frontend/console/CLAUDE.md` tells Claude Code how to list them and how to load one.
- Needs: the packages of the console front-end (`bun install --cwd frontend/console`), and an interactive terminal,
  because the second command asks which packages may give skills.

```bash
bun add --dev @tanstack/intent --cwd frontend/console
(cd frontend/console && bunx @tanstack/intent@latest install)
mv frontend/console/AGENTS.md frontend/console/CLAUDE.md
```

- Then: answer "Choose packages or scopes" to the second command, and select the TanStack packages. With "Enable
  all", any installed package could give instructions to Claude Code, even one that another package brings in.
- The second command writes its block in `AGENTS.md`. Claude Code reads that file only when no `CLAUDE.md` sits in
  the folder or above it, and the repo root has one, so the third command renames the file. Intent goes on updating
  the renamed file. Above the block, add the line that tells to run its commands from `frontend/console`: from the
  repo root, they find no skill.
- Writes: `frontend/console/package.json` (the dependency and the `intent.skills` permission),
  `frontend/console/bun.lock` and `frontend/console/CLAUDE.md`. Commit them.

### Playwright

- Source: https://playwright.dev/agent-cli/installation
- Gives: the `playwright-cli` skill for Claude Code. With it, Claude Code drives a browser on the running console
  front-end: it opens a page, reads its content, clicks and takes a screenshot. The tool and its skill ship inside
  the installed Playwright packages, so they match the installed version.
- Needs: the packages of the console front-end (`bun install --cwd frontend/console`) and the test browser.

```bash
mkdir -p frontend/console/.claude/skills
ln -s ../../node_modules/playwright-core/lib/tools/skills/playwright-cli frontend/console/.claude/skills/playwright-cli
```

- Then: create `frontend/console/.playwright/cli.config.json` with `{ "browser": { "browserName": "chromium" } }`, so
  the tool drives the test browser. Without that file, it drives the Google Chrome of the machine, and downloads a
  browser when the machine has none.
- Then: in `frontend/console/CLAUDE.md`, say how to call the tool: `bunx --no-install playwright cli <command>`, from
  `frontend/console`, and never with `npx`. The skill's header lets `npx playwright` run without a question, and
  `npx` downloads Playwright again when it runs outside `frontend/console`.
- Then: in a Claude Code session that was already open, type `/reload-skills`. The skill appears once Claude Code
  works on a file under `frontend/console`.
- The skill is a link, not the copy that `playwright cli install --skills` makes, because a copy stays as it is when
  Playwright is updated. The link leads nowhere until the packages of the console front-end are installed.
- Writes: the link and the config file. Commit them. The tool writes its screenshots in
  `frontend/console/.playwright-cli/`, which git ignores by itself.
