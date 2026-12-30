import { defineConfig } from "orval"

// Generates the client of our APIs from their OpenAPI schema: the types, and one TanStack Query hook per route.
// 'make generate-api-client' first writes the OpenAPI schema of the API to a JSON file, then runs orval, which reads
// that file. One entry per API.
export default defineConfig({
  controlApi: {
    input: {
      target: "./openapi/control-api.json",
      // The platform's probe calls the health route, not a screen.
      filters: {
        mode: "exclude",
        tags: ["health"],
      },
    },
    output: {
      // One file per tag of the API, with the hooks of its routes. Example: 'demo-jobs.ts'.
      mode: "tags",
      target: "./src/api/generated/control-api/control-api.ts",
      // One file per type, in a folder of their own.
      schemas: "./src/api/generated/control-api/schemas",
      // The names of these files use dashes, as ours do: 'error-response.ts'.
      namingConvention: "kebab-case",
      // Before it writes, orval deletes everything in 'control-api/'. So nothing written by hand goes there.
      clean: true,
      client: "react-query",
      httpClient: "fetch",
      formatter: "oxfmt",
      override: {
        fetch: {
          // An error answer makes the call fail. Without this, TanStack Query would take a 409 for a success.
          forceSuccessResponse: true,
          // A hook gives the body of the answer, not an object that holds the body, the status and the headers.
          includeHttpResponseReturnType: false,
        },
        query: {
          // Cuts the address of a route into pieces to make its query key: '["v1", "control", "projects", "A"]' for
          // project 'A'. TanStack Query compares keys piece by piece, so refreshing 'projects' also refreshes project
          // 'A'. Without this, the key is the whole address in one piece, and nothing links the two.
          shouldSplitQueryKey: true,
        },
      },
    },
  },
})
