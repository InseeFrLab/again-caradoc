import { createMemoryHistory, createRouter, RouterProvider } from "@tanstack/react-router"
import { expect, test } from "vitest"
import { render } from "vitest-browser-react"

import { routeTree } from "../routeTree.gen"

test("the home page shows its heading", async () => {
  // A router of its own for the test, opened on the home page. Its history is kept in memory, not in the address bar.
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: ["/"] }),
  })

  const screen = await render(<RouterProvider router={router} />)

  await expect.element(screen.getByRole("heading", { name: "Hello :)" })).toBeVisible()
})
