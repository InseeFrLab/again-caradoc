# Image of the console. The build context is the repo root:
#   docker build --file frontend/console/Dockerfile --target production .
# One target, 'production': nginx serves the built files. There is no 'development' target, because in development
# the console runs on the machine, with Vite's dev server.
#
# Behind a proxy, set 'HTTP_PROXY', 'HTTPS_PROXY' and 'NO_PROXY' in the shell, then name each one as a build
# argument. Without a value, the argument takes the value of the shell:
#   docker build --build-arg HTTP_PROXY --build-arg HTTPS_PROXY --build-arg NO_PROXY \
#     --file frontend/console/Dockerfile --target production .
# Docker and Podman predefine these three arguments, so no line here declares them and the image does not keep
# their values.

# Builds the files of the production image. No container runs this stage.
# The build must give the same files here as on our machines, where Node runs Vite. So this stage starts from a
# Node image. bun's own image has no Node: bun runs Vite itself there, and the files come out different.
# The full image address works the same on Docker and Podman.
FROM docker.io/library/node:26-trixie-slim AS build

# bun installs the packages and runs the 'build' command of 'package.json'. It is one program file: this line copies
# that file from bun's own image, at a fixed version, so every build uses the same bun.
COPY --from=docker.io/oven/bun:1.3.14-slim /usr/local/bin/bun /usr/local/bin/bun

WORKDIR /app

# The packages first: this layer is rebuilt only when 'package.json' or 'bun.lock' changes. A change in our code
# leaves it in the cache.
COPY frontend/console/package.json frontend/console/bun.lock ./
# 'bun install' downloads the packages into bun's cache folder, then installs them from there into 'node_modules'.
# The cache mount keeps that folder from one build to the next, outside the image. So a later build downloads only
# the packages the folder does not hold yet.
# '--frozen-lockfile' installs the exact versions of 'bun.lock', and fails when 'package.json' no longer matches it.
RUN --mount=type=cache,target=/root/.bun/install/cache \
    bun install --frozen-lockfile

# The console's own files. '.dockerignore' leaves out the 'node_modules' of the machine, so the packages installed
# above stay in place.
COPY frontend/console/ ./
# The 'build' command of 'package.json'. bun first runs 'prebuild', which keeps in the DSFR's styles only the icons
# and the components that our code uses. Then the TypeScript compiler checks the types, and Vite writes the built
# files to '/app/dist'. A type error stops the image build.
RUN bun run build


# The final image holds nginx and the built files: no bun, no packages, no source code.
# The base image already sets the rest. It runs nginx as user 101, given as a number, so a platform such as
# Kubernetes can check that it is not root. It listens on port 8080, and its command starts nginx.
FROM docker.io/nginx/nginx-unprivileged:1.30-alpine-slim AS production

# Our server replaces the one of the base image.
COPY frontend/console/nginx.conf /etc/nginx/conf.d/default.conf
# Only the built files are taken from the 'build' stage.
COPY --from=build /app/dist /usr/share/nginx/html
