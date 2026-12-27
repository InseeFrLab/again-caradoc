import { expect, test } from "@playwright/test"

test("the home page loads", async ({ page }) => {
  await page.goto("/")

  await expect(page.getByRole("heading", { name: "Bienvenue sur Again Caradoc" })).toBeVisible()
})

// No test calls the Control API yet, because no screen does. The first screen that calls it brings such a test.
