import { expect, test } from "vitest"

import { renderApp } from "../testing/render-app"

test("the home page shows its heading", async () => {
  const screen = await renderApp("/")

  await expect.element(screen.getByRole("heading", { name: "Bienvenue sur Again Caradoc" })).toBeVisible()
})
