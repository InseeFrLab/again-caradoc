.PHONY: install write-openapi-schema generate-api-client check-api-client lint-and-format \
	check-lint-and-format typecheck test check test-e2e start start-services start-console stop-services \
	build-production-images

# ----------------------------------------------------------------------------------------------------------------------
# Settings -------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------

# The tool that runs the containers: 'docker' or 'podman'. Example: make start CONTAINER_TOOL=podman
CONTAINER_TOOL ?= docker

# Passes the proxy variables of the shell to an image build. An argument without a value takes the value of the
# shell, and passes nothing when the shell does not set it.
PROXY_BUILD_ARGUMENTS = --build-arg HTTP_PROXY --build-arg HTTPS_PROXY --build-arg NO_PROXY

# ----------------------------------------------------------------------------------------------------------------------
# Install --------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------

# Install every workspace member, the console's packages, the browser of the tests and the git hook.
install:
	uv sync --all-packages
	bun install --cwd frontend/console
	bun run --cwd frontend/console playwright install chromium
	uv run pre-commit install

# ----------------------------------------------------------------------------------------------------------------------
# API client -----------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------

# Write the OpenAPI schema of the Control API, which lists its routes and its types. The two targets below need
# it. Git and the images leave this file out, because each run writes it again.
write-openapi-schema:
	uv run --all-packages python backend/services/control-api/scripts/write_openapi_schema.py \
		frontend/console/openapi/control-api.json

# Write the code that the console front-end uses to call the Control API: the types and the hooks. Run it after a
# change to a route, review the changed files, then commit them with the route.
generate-api-client: write-openapi-schema
	bun run --cwd frontend/console generate-api-client

# Report the files of that code that no longer match the Control API. Changes none of them.
# The '@' keeps 'make' from printing the recipe. Otherwise, its message would show even when all is up to date.
check-api-client: write-openapi-schema
	@bun run --cwd frontend/console check-api-client \
		|| { echo "If files are listed above, run 'make generate-api-client', then review them."; exit 1; }

# ----------------------------------------------------------------------------------------------------------------------
# Checks ---------------------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------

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

# Run the tests that need nothing running: the back-end tests, then the component tests of the console front-end,
# in a real browser that shows no window.
test:
	uv run --all-packages pytest
	bun run --cwd frontend/console test

# Run every check that needs nothing running: format, lint, the API client, types and the tests above.
check: check-lint-and-format check-api-client typecheck test

# Run the console's end-to-end tests, against the running console and the real Control API. The services and the
# dev server are started when they do not run yet, then stopped.
test-e2e:
	bun run --cwd frontend/console test:e2e

# ----------------------------------------------------------------------------------------------------------------------
# Local development ----------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------

# Start everything for development: the services in containers, and the console's dev server on the machine. Ctrl+C
# stops both. When the run button of an IDE starts this target, no terminal takes Ctrl+C: stop the run with the stop
# button of the IDE.
# The recipe starts a second 'make' and gives it the two targets below. '$(MAKE)' is the path of the 'make' program
# that is running, so the second one is the same program. It receives the variables given on the command line, such
# as 'CONTAINER_TOOL'. '--jobs=2' lets it run two targets at the same time, so the two share the terminal. Without
# it, 'make' would start the dev server only after the services have ended.
start:
	$(MAKE) --jobs=2 start-services start-console

# Build and start the services. A service restarts when its code changes. Ctrl+C stops them.
# '--menu=false' turns off Compose's keyboard shortcuts. With them, Compose takes the keyboard for itself, and Ctrl+C
# no longer stops the dev server that 'start' runs in the same terminal.
start-services:
	$(CONTAINER_TOOL) compose --file infra/compose.yaml up --build --watch --menu=false

# Start the console's dev server, on http://localhost:5180. A page updates when its code changes. Ctrl+C stops it.
# '--clearScreen false' keeps Vite from clearing the terminal, which would hide the lines of the services.
start-console:
	bun run --cwd frontend/console dev --clearScreen false

# Stop the services and remove their containers. This target leaves the console's dev server running: that one stops
# when 'start' or 'start-console' is stopped.
stop-services:
	$(CONTAINER_TOOL) compose --file infra/compose.yaml down

# ----------------------------------------------------------------------------------------------------------------------
# Production images ----------------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------------------------------

# Build the production image of every component, as 'caradoc-<component>:production'. Development does not need
# them: this checks that they still build.
# 'production' is the name of the Dockerfile target, not of an environment. It keeps these images apart from the
# development image, which Compose builds under the name 'caradoc-control-api'.
build-production-images:
	$(CONTAINER_TOOL) build $(PROXY_BUILD_ARGUMENTS) --file backend/services/control-api/Dockerfile \
		--target production --tag caradoc-control-api:production .
	$(CONTAINER_TOOL) build $(PROXY_BUILD_ARGUMENTS) --file frontend/console/Dockerfile \
		--target production --tag caradoc-console:production .
