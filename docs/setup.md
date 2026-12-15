# Setup

Run every command from the repo root.

## Backend

### FastAPI coding assistance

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

### Temporal coding assistance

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

## Frontend

### Console packages

- Source: https://bun.com/docs/pm/cli/install
- Gives: the console's packages, with its tools: Vite, TypeScript, Oxlint and Oxfmt.
- Needs: bun, and Node.js 22.12 or later. Node.js 20 works too, from 20.19.

```bash
bun install --cwd frontend/console
```

- Writes: `frontend/console/node_modules/`. Git ignores that folder, so each clone runs the command.

## Git hooks

- Source: https://pre-commit.com/#3-install-the-git-hook-scripts
- Gives: the checks of `.pre-commit-config.yaml` run on every commit, on the Python code and on the console.
- Needs: the dev tools installed (`uv sync --all-packages`) and the console's packages
  (`bun install --cwd frontend/console`).

```bash
uv run pre-commit install
```

- Writes: `.git/hooks/pre-commit`. Git does not version that file, so each clone runs the command once.

## Containers

### Docker coding assistance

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

### Local services

- Gives: the services running in containers. A service restarts when its code changes.
- Needs: Docker with Compose, or Podman with `docker-compose`, which `podman compose` runs.

```bash
cp infra/.env.example infra/.env
make start
```

- Then: Ctrl+C stops the services, and `make stop` removes their containers. With Podman, add `CONTAINER_TOOL=podman`
  to both `make` commands.
- Writes: `infra/.env`. Git ignores that file, so each clone runs the copy once.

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
