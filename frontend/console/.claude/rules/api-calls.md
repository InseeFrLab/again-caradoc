# Calls to the APIs

A screen calls an API with a hook that orval generates from the OpenAPI schema of the API: one hook per route, with its
types. The hooks are in `src/api/generated/`. They run on TanStack Query, which sends the call and keeps the answer in
memory, and they use the browser's own `fetch`.

## The generated client

- Never write by hand a `fetch` to one of our APIs, or the type of what it answers. When a hook is missing, the route
  is missing in the API, or the client is out of date.
- Never edit a file of `src/api/generated/`, and add none there, because orval deletes the whole folder before it
  writes.
- After a change to a route, run `make generate-api-client` from the repo root. `make check` fails when a file is out of
  date.
- Then read what changed in the folder: the name of the hook, the fields and their types. It must match what you changed
  in the route. If something else changed, find out why before you go on.

## Calling a hook

- The hook of a route that reads data is a query: it sends the call when the screen shows. The hook of a route that
  changes something is a mutation: it sends the call when the screen calls `mutate`.

  ```tsx
  const startDemoJob = useStartDemoJob()

  <Button onClick={() => startDemoJob.mutate()}>Lancer un job de démonstration</Button>
  {startDemoJob.isSuccess && <p>{startDemoJob.data.job_id}</p>}
  ```

- Call a hook without generics, as in `useStartDemoJob()`, never `useStartDemoJob<...>()`. TypeScript finds the types
  alone, and giving one by hand can make them wrong.
- When a call fails, `error.info?.error_code` says what went wrong. `api-errors.md` says how a screen turns it into a
  French sentence. Two parts of the error can be missing. `info` is missing when the answer is not JSON, such as a page
  that a proxy sends. `status` is missing too when no answer came. So a screen always has its generic sentence.
- A query that waits for the network has `isPending` and `isPaused` true, but `isLoading` false. So a screen that has no
  data yet checks `isPending`. When `isPaused` is true, it shows a message instead of a loading state, because nothing
  is loading.
- A mutation never waits for the network: offline, it fails at once. `src/query-client.ts` says why.

## Query keys

A query key is the name under which TanStack Query keeps an answer. To invalidate a key is to say that its answer is out
of date: TanStack Query then asks for it again.

- Never write a query key by hand. Each generated query comes with a function that gives its key, such as
  `getListProjectsQueryKey()`.
- After a mutation, invalidate the narrowest key that covers what changed. A key also covers every path below it: the
  key of one project covers the sources of that project.

## Not set up yet

Ask before building any of these.

- **The token of the user.** How it travels is not decided. orval can send every call through one function of ours, its
  `mutator`, so the token would be added in one place.
- **The retry of a failed query.** By default, TanStack Query sends it three more times, whatever the error. So a
  refusal, such as a 403, shows only after several seconds. The first screen that reads data settles it.
- **Loading data before a page shows**, in the `loader` of a route. Load the skill
  `@tanstack/react-router#compositions/router-query` first: the router then needs the query client in its context, and
  `defaultPreloadStaleTime: 0`.
- **The progress of an upload.** `fetch` does not report it in every browser, so that one call needs another way.
