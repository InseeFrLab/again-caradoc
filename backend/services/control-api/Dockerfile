# Image of the Control API. The build context is the repo root:
#   docker build --file backend/services/control-api/Dockerfile --target production .
# Two targets: 'development' restarts the server when the code changes, 'production' holds only the virtual
# environment.
#
# Behind a proxy, set 'HTTP_PROXY', 'HTTPS_PROXY' and 'NO_PROXY' in the shell, then name each one as a build
# argument. Without a value, the argument takes the value of the shell:
#   docker build --build-arg HTTP_PROXY --build-arg HTTPS_PROXY --build-arg NO_PROXY \
#     --file backend/services/control-api/Dockerfile --target production .
# Docker and Podman predefine these three arguments, so no line here declares them and the image does not keep
# their values.

# The stage both targets start from. The full image address works the same on Docker and Podman.
FROM docker.io/library/python:3.14-slim-trixie AS dependencies

# Settings for uv, in the order of the lines:
# - compile the '.py' files at build time, so the server starts faster;
# - copy the packages into '.venv': uv cannot link them to its cache, which is a mount outside the image;
# - do not install the 'dev' dependency groups;
# - use the image's Python, never download one.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=0

# uv at a fixed version, so every build uses the same one.
RUN pip install --no-cache-dir --root-user-action=ignore uv==0.13.13

# The project's folder in the image.
WORKDIR /app

# The dependencies first, without our own packages ('--no-install-workspace'): this layer is rebuilt only when
# 'uv.lock' or the root 'pyproject.toml' changes. A change in our code leaves it in the cache.
# The two files are copied, not bind-mounted as in the uv docs, because the second install needs them in the image
# too.
COPY pyproject.toml uv.lock ./
# The cache mount keeps uv's downloads from one build to the next, outside the image.
# '--frozen' installs from 'uv.lock' alone: the 'pyproject.toml' files of our packages are not in the image here.
# '--package control-api' installs what this service needs, not the whole workspace.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-workspace --package control-api

# Only the shared libraries and this service: the code of another service does not enter this image, and a change
# there rebuilds nothing here.
COPY backend/libs/ backend/libs/
COPY backend/services/control-api/ backend/services/control-api/


# The image for local work, built with '--target development'.
FROM dependencies AS development

# Our own packages are added as links to '/app/backend/': Python runs the code from there, so a file that Compose
# syncs takes effect at the next restart.
# '--frozen', not '--locked': uv cannot check 'uv.lock' against a workspace whose other services are not in the
# image. The git hook 'uv-lock-check' makes that check.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --package control-api

# 'PATH': the commands of '.venv', such as 'fastapi', are found without 'uv run'.
# 'PYTHONUNBUFFERED': Python writes each log line at once, instead of keeping lines in memory.
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
# Documents the port the server listens on. It opens nothing.
EXPOSE 8000
# 'fastapi dev' restarts the server when a file changes. '--host 0.0.0.0' makes it reachable from outside the
# container: by default it listens on '127.0.0.1' only.
CMD ["fastapi", "dev", "--entrypoint", "control_api.main:app", "--host", "0.0.0.0", "--port", "8000"]


# Prepares the virtual environment of the production image. No container runs this stage.
FROM dependencies AS build

# '--no-editable' copies our packages into '.venv' instead of linking them, so the final image needs no source
# folder. '--frozen' for the same reason as in the 'development' stage.
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-editable --package control-api


# The final image starts again from the plain Python image: no uv, no source code.
FROM docker.io/library/python:3.14-slim-trixie AS production

# A regular user for the server, so the app does not run as root.
RUN useradd --uid 10001 --no-create-home caradoc

# Only the virtual environment is taken from the 'build' stage.
WORKDIR /app
COPY --from=build /app/.venv /app/.venv

# The same two variables as in the 'development' stage.
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
# The user is given as a number, so a platform such as Kubernetes can check that it is not root.
USER 10001
EXPOSE 8000
# 'fastapi run' listens on '0.0.0.0' by default, so it needs no '--host'.
CMD ["fastapi", "run", "--entrypoint", "control_api.main:app", "--port", "8000"]
