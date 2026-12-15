# Setup

Run every command from the repo root.

The page follows the order of a first setup: install, then run. The last part sets up the coding assistance, which
is done once for the repo, not once per clone.

## Install

`make install` runs the three commands of this part, in this order.

### Python packages

- Source: https://docs.astral.sh/uv/concepts/projects/sync/
- Gives: the packages of every workspace member, with the dev tools: Ruff, ty and pre-commit.
- Needs: uv.

```bash
uv sync --all-packages
```

- Writes: the root `.venv/`. Git ignores that folder, so each clone runs the command.

### Console packages

- Source: https://bun.com/docs/pm/cli/install
- Gives: the console's packages, with its tools: Vite, TypeScript, Oxlint and Oxfmt.
- Needs: bun, and Node.js 22.12 or later. Node.js 20 works too, from 20.19.

```bash
bun install --cwd frontend/console
```

- Writes: `frontend/console/node_modules/`. Git ignores that folder, so each clone runs the command.

### Git hooks

- Source: https://pre-commit.com/#3-install-the-git-hook-scripts
- Gives: the checks of `.pre-commit-config.yaml` run on every commit, on the Python code and on the console.
- Needs: the dev tools installed (`uv sync --all-packages`) and the console's packages
  (`bun install --cwd frontend/console`).

```bash
uv run pre-commit install
```

- Writes: `.git/hooks/pre-commit`. Git does not version that file, so each clone runs the command once.

## Run

### Local development

- Gives: the services running in containers, and the console on http://localhost:5180, served by Vite's dev server
  on the machine. A service restarts when its code changes, and a page of the console updates when its code changes.
- Needs: Docker with Compose, or Podman with `docker-compose`, which `podman compose` runs. Also the console's
  packages (`bun install --cwd frontend/console`).

```bash
cp infra/.env.example infra/.env
make start
```

- Then: open http://localhost:5180. Ctrl+C stops everything, and `make stop` removes the containers. With Podman, add
  `CONTAINER_TOOL=podman` to both `make` commands. With Podman, the prompt also comes back before the containers have
  stopped: they stop a moment later.
- The services and the dev server share the terminal. To give each its own, run `make start-services` in one
  terminal and `make start-console` in another.
- The console calls an API on its own address: the dev server passes every path under `/v1/control/` on to the
  Control API. So the browser needs no CORS. In production, the ingress does this routing.
- Writes: `infra/.env`. Git ignores that file, so each clone runs the copy once.

### Production images

- Gives: the production image of every component, named `caradoc-<component>:production`. Development does not need
  them: the command checks that they still build.
- Needs: Docker or Podman.

```bash
make build-production-images
```

- Then: with Podman, add `CONTAINER_TOOL=podman`.

### Behind a proxy

- Gives: the image builds and the containers reach the outside through the proxy.
- Needs: the address of the proxy. Without a proxy, skip this part: nothing is passed.

Set the three variables in the shell, or write them in `infra/.env`, then run `make start`:

```bash
export HTTP_PROXY=http://<proxy-host>:<port>
export HTTPS_PROXY=http://<proxy-host>:<port>
export NO_PROXY=localhost,127.0.0.1
```

- `NO_PROXY` lists the hosts to reach without the proxy.
- `make build-production-images` reads the three variables from the shell only, not from `infra/.env`.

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
