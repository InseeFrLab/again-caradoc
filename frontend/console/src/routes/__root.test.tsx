import { expect, test } from "vitest"
import { userEvent } from "vitest/browser"

import { renderRoute } from "../testing/render-route"

// These tests are about the frame that every page shares: skip links, header and footer. They show it around the home
// page.

test.for([
  {
    tabPresses: 1,
    linkName: "Contenu",
    targetRole: "main",
  },
  {
    tabPresses: 2,
    linkName: "Pied de page",
    targetRole: "contentinfo",
  },
] as const)("the skip link '$linkName' leads to its part of the page", async ({ tabPresses, linkName, targetRole }) => {
  const screen = await renderRoute("/")
  // The router shows the page a moment after 'renderRoute' returns, so wait for it before pressing a key.
  await expect.element(screen.getByRole("main")).toBeVisible()

  // A keyboard user reaches the skip links with the first presses of the Tab key, then follows one with Enter.
  for (let press = 0; press < tabPresses; press++) {
    await userEvent.tab()
  }
  await expect.element(screen.getByRole("link", { name: linkName })).toHaveFocus()
  await userEvent.keyboard("{Enter}")

  // ':target' is the element that the address of the page points to, after the '#'.
  await expect.poll(() => document.querySelector(":target")).toBe(screen.getByRole(targetRole).element())
})

test.for([
  {
    placeName: "header",
    placeRole: "banner",
  },
  {
    placeName: "footer",
    placeRole: "contentinfo",
  },
] as const)("the display settings open from the $placeName", async ({ placeRole }) => {
  const screen = await renderRoute("/")
  const displaySettings = screen.getByRole("dialog", { name: "Paramètres d'affichage" })

  await screen.getByRole(placeRole).getByRole("button", { name: "Paramètres d'affichage" }).click()

  await expect.element(displaySettings).toBeVisible()
  await expect.element(displaySettings.getByRole("radio", { name: "Thème sombre" })).toBeVisible()
})
