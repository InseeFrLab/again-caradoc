.PHONY: install lint-and-format check-lint-and-format typecheck start stop

# The tool that runs the containers: 'docker' or 'podman'. Example: make start CONTAINER_TOOL=podman
CONTAINER_TOOL ?= docker

# Install every workspace member, the console's packages and the git hook.
install:
	uv sync --all-packages
	bun install --cwd frontend/console
	uv run pre-commit install

# Rewrite files: apply the lint fixes, then format.
lint-and-format:
	uv run ruff check --fix
	uv run ruff format
	bun run --cwd frontend/console lint:fix
	bun run --cwd frontend/console fmt

# Report lint and formatting problems. Changes nothing.
check-lint-and-format:
	uv run ruff check
	uv run ruff format --check
	bun run --cwd frontend/console lint
	bun run --cwd frontend/console fmt:check

# Report type errors. Changes nothing.
typecheck:
	uv run --all-packages ty check
	bun run --cwd frontend/console typecheck

# Build and start the services. A service restarts when its code changes. Ctrl+C stops them.
start:
	$(CONTAINER_TOOL) compose --file infra/compose.yaml up --build --watch

# Stop the services and remove their containers.
stop:
	$(CONTAINER_TOOL) compose --file infra/compose.yaml down
