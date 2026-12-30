import { createMemoryHistory, createRouter } from "@tanstack/react-router"
import { render, type RenderResult } from "vitest-browser-react"

import { App } from "../app"
import { routeTree } from "../routeTree.gen"

// Render the app in a component test, opened on one path. It is the same 'App' as the real one, so the page comes with
// its header and its footer.
// Each call creates a new router, so two tests never share one, or the address it is on. That router keeps its
// history in memory: the test starts on the path it asks for, and the address bar of the test page does not change.
export function renderApp(path: string): Promise<RenderResult> {
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: [path] }),
  })

  return render(<App router={router} />)
}
