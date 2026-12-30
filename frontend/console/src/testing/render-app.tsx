import { createMemoryHistory, createRouter } from "@tanstack/react-router"
import { render, type RenderResult } from "vitest-browser-react"

import { App } from "../app"
import { createQueryClient } from "../query-client"
import { routeTree } from "../routeTree.gen"

// Render the app in a component test, opened on one path. It does for a test what 'main.tsx' does for the real app: it
// builds a router and a query client, then renders 'App'. So the page comes with its header and its footer.
// Each call builds a new router and a new query client, so two tests never share them.
export function renderApp(path: string): Promise<RenderResult> {
  // -------------------------------------------------------------------------------------------------------------------
  // Router: opens the page of the path --------------------------------------------------------------------------------
  // -------------------------------------------------------------------------------------------------------------------

  // It keeps its history in memory. So the test starts on the path it asks for, and the address bar of the test page
  // does not change.
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: [path] }),
  })

  // -------------------------------------------------------------------------------------------------------------------
  // Query client: sends the calls to the APIs and keeps their answers -------------------------------------------------
  // -------------------------------------------------------------------------------------------------------------------

  // A new one has no answer in memory, so a test never reads one that an earlier test received.
  const queryClient = createQueryClient()

  // By default, a failed query is sent three more times, with a longer wait each time. A test of an error would then
  // wait for seconds, so a failed query is sent once here.
  queryClient.setDefaultOptions({
    ...queryClient.getDefaultOptions(),
    queries: {
      retry: false,
    },
  })

  // -------------------------------------------------------------------------------------------------------------------
  // App: the same component as in the real app ------------------------------------------------------------------------
  // -------------------------------------------------------------------------------------------------------------------

  return render(<App router={router} queryClient={queryClient} />)
}
