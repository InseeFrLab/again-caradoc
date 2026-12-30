import { expect, test } from "@playwright/test"

test("the home page loads", async ({ page }) => {
  await page.goto("/")

  await expect(page.getByRole("heading", { name: "Bienvenue sur Again Caradoc" })).toBeVisible()
})

test("the button starts a demo job", async ({ page }) => {
  await page.goto("/")

  await page.getByRole("button", { name: "Lancer un job de démonstration" }).click()

  // The Control API gives a new ID at each call, so the test checks its form only.
  await expect(page.getByRole("status")).toHaveText(/Identifiant : [0-9a-f-]{36}$/)
})
