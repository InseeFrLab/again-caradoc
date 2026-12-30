import { http, HttpResponse } from "msw/http"
import { network } from "virtual:msw"
import { expect, test } from "vitest"

import { getStartDemoJobUrl } from "../api/generated/control-api/demo-jobs"
import type { ErrorResponse } from "../api/generated/control-api/schemas"
import { renderApp } from "../testing/render-app"

test("the home page shows its heading", async () => {
  const screen = await renderApp("/")

  await expect.element(screen.getByRole("heading", { name: "Bienvenue sur Again Caradoc" })).toBeVisible()
})

test("shows the ID of the demo job that the button starts", async () => {
  const screen = await renderApp("/")

  await screen.getByRole("button", { name: "Lancer un job de démonstration" }).click()

  // The ID comes from the success answer of the route, in 'src/testing/api-handlers.ts'.
  await expect
    .element(screen.getByRole("status"))
    .toHaveTextContent("Job de démonstration lancé. Identifiant : 019b6b5e-7c3a-7d10-8f2e-3a5c9d1b4e60")
})

test("shows an error when the demo job cannot start", async () => {
  network.use(
    http.post<never, never, ErrorResponse>(getStartDemoJobUrl(), () =>
      HttpResponse.json(
        {
          error_code: "internal_error",
          message: "An unexpected error occurred.",
          request_id: null,
        },
        {
          status: 500,
        },
      ),
    ),
  )
  const screen = await renderApp("/")

  await screen.getByRole("button", { name: "Lancer un job de démonstration" }).click()

  await expect
    .element(screen.getByRole("alert"))
    .toHaveTextContent("Le job de démonstration n'a pas pu être lancé. Réessayez dans quelques instants.")
})
