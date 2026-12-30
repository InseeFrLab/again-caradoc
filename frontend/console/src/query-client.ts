import { QueryClient } from "@tanstack/react-query"

// Build the client of TanStack Query. It sends the calls to the APIs and keeps their answers in memory, for every
// screen. 'main.tsx' builds one for the app, and 'renderApp' builds one per component test.
export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      // A mutation is a call that changes something, such as starting a job. By default, TanStack Query keeps it
      // waiting while the browser is offline, and sends it when the connection is back. A job could then start long
      // after the click. With 'always', the call is sent at once, so it fails and the user sees the error.
      mutations: {
        networkMode: "always",
      },
    },
  })
}
