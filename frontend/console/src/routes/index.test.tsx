import { expect, test } from "vitest"

import { renderRoute } from "../testing/render-route"

test("the home page shows its heading", async () => {
  const screen = await renderRoute("/")

  await expect.element(screen.getByRole("heading", { name: "Bienvenue sur Again Caradoc" })).toBeVisible()
})
