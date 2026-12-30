# Project instructions

## What this repo is

A RAG platform for one French public administration. Administrators bring documents in from three kinds of source
(upload, Git repository, S3 bucket), review what changed, and publish. The administration's users question the
published documents in a chat and get answers that cite them.

A document goes through four steps: scan, review by an administrator, acquisition (parse, chunk, index), publication.
Each scan, acquisition and publication is a job, and every job is one Temporal workflow. A nightly run does the
housekeeping.

## Commands

Commands run from the repo root, through the root `Makefile`. Read it for the targets.

## Architecture

- **Catalog**: PostgreSQL, one database.
- **Search**: Elasticsearch, one index. One entry per chunk, with a `status`: `draft`, `published` or `inactive`.
- **Files**: S3-compatible storage. The documents bucket holds the original files, with versioning on. The processing
  bucket holds what the platform builds from them.
- **Jobs**: Temporal, self-hosted, Python SDK. One task queue per worker type: `control`, `sync`, `parse`, `chunk`,
  `index`, `publish`, `delete`, `notify`. The `control` worker also runs the workflow code.
- **APIs**: FastAPI. Each API verifies the identity provider's token itself. The Control API serves the administrators
  and starts the jobs. The Jobs API serves job progress to the console, which polls it every few seconds. The Query
  API serves the chat: retrieval and generation.
- **Models**: one LLM gateway (LiteLLM).
- **Identity**: the administration's identity provider (OIDC). No local accounts.
- **Front-ends**: two single-page applications, the console and the chat, built with the French State design system
  (DSFR).

## Vocabulary

Each word has one meaning in the code.

- **User**: a person of the administration, logged in through the identity provider.
- **Administrator**: a user listed on a project, who manages it in the console. **Platform admin**: a user with the
  `platform_admin` role of the identity provider, who creates projects.
- **Origin**: where the files of a Git or S3 source live. An upload source has no origin. **Deposit**: the files sent to
  an upload source in one upload session.
- **Document**: one file at one path inside one source. **Version**: the content of a document as it was fetched at one
  time. A document has several versions.
- **Change**: what happened to a document: an addition, a modification or a removal. A removal is a change, never a
  version.
- **Published project version**: the project's documents as the last publication left them. **Draft**: the next one,
  built by the acquisitions and invisible to the chat.
- **Original**: a version's file, as it was fetched. **Artifacts**: everything the acquisition built from it: the parsed
  file, the chunks file, the chunk rows and the indexed chunks.
- **Job**: one run of a workflow that an administrator starts, such as a scan, an acquisition or a publication. It has
  one row in `job`. The nightly run is not a job.

Names use the full term: `document_version_id`, never `version_id` or `doc_id`.

One verb per action. For deletion, it is `delete`: no `erase`, `clean` or `purge`. When only a part goes, the name says
which part: `delete_superseded_version_artifacts`.

## Hard rules

### Data

- The catalog is the source of truth. Elasticsearch is corrected towards it, never the other way round.
- When one operation writes to the catalog and to Elasticsearch or S3, write the catalog last. A publication switches
  the index first, then commits one catalog transaction. A deletion empties the other stores first, then records it in
  the catalog.
- A deleted document or version keeps its row in the catalog, as a trace.
- The chat reads the published project version only. Only a publication changes it.
- Every call to a store or an external service has its own timeout, so a stuck call ends with a clear error.

### Security

- A source's secrets, such as a Git token, live in the secret manager only. The catalog holds a reference. A
  component's own credentials come from its settings. Never a secret in the catalog, a log, a response or a command
  line.
- Access is checked on the server, on every request. Find an object's project from the object itself, in the catalog,
  never from a project id sent in the request. Example: to delete a document, load it, then check the user's rights on
  its project.
- Every LLM, embedding and reranker call goes through the LLM gateway. Never call a provider SDK directly.
- Logs are structured JSON. Each line carries the ids that apply: the request id in an API, the job id in a job, the
  project id when there is one as an example. Never file content. One exception: in a front-end image, nginx's own error
  and startup lines stay text, because nginx has no setting for their format.

### Scope

- Keep v1 simple. Do not add edge-case handling, caches or options that were not asked for.
- Read the current official docs of a library or framework before using it or proposing a pattern with it. Prefer its
  docs MCP server or its bundled skill when one is available. Use current APIs and recommended patterns, never
  remembered ones.
- Code or files I give you are input to review, not a model to copy. Check them against the current docs and our
  rules, say what is wrong or dated, and propose the correction.
- Before recommending a design that has several valid ways, read how recognized production applications built on the
  same stack do it, in their source code. Name each application and what it does. Their choice is evidence, not the
  answer: when it does not fit our rules or constraints, say so. Skip this for a small choice, because a survey costs
  time and tokens.
- Consult me before any important decision.

## Conventions

### Code

- Screen labels are French. Code, identifiers, comments and documentation are English.
- In a code comment, in any language, put single quotes around a name taken from the code: a module, a function, a
  class, a variable, a parameter, a field. Never backticks or double quotes. This covers docstrings and doc comments
  too. Example: `'ProcessorFormatter' adds the '_record' field`.

### API

- Each API has its own versioned prefix. Example: the Control API under `/v1/control/`, the Jobs API under
  `/v1/jobs/`.
- The route files of a version sit in a folder named after it, `routes/v1/`. Its `__init__.py` sets the prefix and
  gathers the routes. A route outside the prefix, such as `/health`, stays in `routes/`, so the folder shows what is
  under the prefix.
- A schema is a class that describes what an API receives or answers, such as `JobStartedResponse`. It never sits in
  a route file: it goes in `schemas/`, with one file per subject. A schema that every API uses, such as
  `ErrorResponse`, goes in `caradoc_core/schemas/`. The word "model" is kept for the tables of the catalog.
- A route never returns a table directly, but a schema that names each field. Otherwise, a new column of the table
  would show up in the API without anyone deciding it.
- Every request carries the identity provider's token. How it travels, in a bearer header or in a secure cookie, is
  not decided yet: ask before building the token check.
- The health route `/health` is the one exception to both: it sits outside the prefix and takes no token, because
  the platform's probe calls it without one.
- Starting a job answers `202` with `{job_id}`.
- The name of a route's function is public, because the front-end client is generated from it: `start_demo_job`
  gives the hook `useStartDemoJob`. So write a verb, then the full name of what it acts on:
  `list_source_documents`, not `list` or `get_docs`.
- That name is unique inside one API. Otherwise, orval, the tool that generates the client, refuses to run.
- A change to a route or to its types changes the client. So run `make generate-api-client`, and update the front-end
  in the same change.
- A FastAPI dependency is exported with an `Annotated` alias next to it, so a route declares a type instead of repeating
  `= Depends(...)`.
- Each API builds its application in a function, `create_application`, which takes the values it needs as arguments.
  Its entry module calls that function once, and a test calls it too, so the test gets an application of its own. The
  FastAPI skill prefers a module-level `app` to such a function: keep the function. What a route needs during a
  request still comes from a dependency, as the skill says.

### Containers

- A Dockerfile and a Compose file work with Docker and with Podman, because the administration may require Podman. So
  test a change to one of them with both tools.
- A Dockerfile has no `# syntax` line, even though the Docker docs recommend one. With that line, Docker asks Docker Hub
  for a Dockerfile reader at each build, and Podman ignores the line. So a Dockerfile uses only what both tools read on
  their own.
- A Dockerfile has no `HEALTHCHECK`, because Podman ignores it in its default image format. The platform's probe calls
  `/health` instead.
- Both files work with or without a proxy. A Dockerfile declares no proxy variable, because Docker and Podman already
  accept `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` as build arguments. The Compose file passes the three to the build
  and to the container when they are set, and passes nothing otherwise.

## Known traps

Add an entry here every time we lose time on something.

- Always sync with `uv sync --all-packages`, never a plain `uv sync`. A plain `uv sync` installs only what the root
  project needs, so it removes from `.venv` what only the members need. The FastAPI skill link, which points into
  `.venv`, then leads nowhere.
- Start a service with its import string, as in `fastapi run --entrypoint control_api.main:app`, never with a file
  path. With a file path, the `fastapi` command imports the module itself, before uvicorn sets up its loggers. So
  uvicorn puts its own handlers back, and its lines leave in uvicorn's format instead of JSON.
- Build a front-end on a Node image with the bun program copied in, never on bun's own image. That image has no
  Node, so bun runs Vite in its place, and the built files differ from the ones built on a developer's machine.
- Never pass `--no-cache` to `docker build` to time or test a step that uses a cache mount. With that flag, Docker
  starts the step with an empty cache mount, so the step downloads everything again. Podman keeps the cache mount.
- A program that shares a terminal with `docker compose up` needs `--menu=false` on the Compose command. Otherwise,
  Compose's keyboard shortcuts take the keyboard for themselves, so Ctrl+C sends no signal, and the other program
  never stops. `make start` runs the services and the console's dev server in one terminal this way.
- To keep a path out of a development container, name it in two places: in `.dockerignore`, and in the `ignore` list
  of the watch rules of `infra/compose.yaml`. The two do different jobs. `.dockerignore` says what the build of an
  image may copy. The watch rules say which changed files `make start` copies into the running container. The watch
  reads `.dockerignore` too, but ours holds a `*` line, and the watch then uses only its `!` lines. So with `**/tests`
  in `.dockerignore` alone, the image has no tests, but a test file that changes is still copied into the container.
