// Vitest runs this file in the browser before each file of component tests. It prepares the DSFR, then MSW.

// The styles of the DSFR, the file that 'index.html' links.
import "@codegouvfr/react-dsfr/main.css"
import { network } from "virtual:msw"
import { afterEach } from "vitest"

import { startDsfr } from "../dsfr"
import { successHandlers } from "./api-handlers"

// ---------------------------------------------------------------------------------------------------------------------
// DSFR: its styles and its script -------------------------------------------------------------------------------------
// ---------------------------------------------------------------------------------------------------------------------

// The real app starts with 'index.html', which loads the styles of the DSFR, then with 'main.tsx', which starts its
// script and renders 'App'. A component test uses neither: Vitest opens a page of its own, and the test renders 'App'
// itself, with 'renderApp', to choose the route and to get a new router and a new query client each time.
// So this file does the two steps again: the first import above loads the styles, and this call starts the script.
// Without them, a DSFR component has no styles in a test, its link to a route is not a link, and its menu or its
// dialog does not open.
startDsfr()

// ---------------------------------------------------------------------------------------------------------------------
// MSW: the answers of the APIs ----------------------------------------------------------------------------------------
// ---------------------------------------------------------------------------------------------------------------------

// MSW answers the calls to the APIs in place of the back end.
network.configure({
  handlers: successHandlers,
  // A call that no handler answers gets a 500, and MSW prints an error that names it. By default, it would go to the
  // dev server of the tests, and MSW would only print a warning.
  onUnhandledFrame: "error",
  context: {
    // MSW prints no line for the calls that a handler answers.
    quiet: true,
  },
})
await network.enable()

// Remove the handlers that a test added with 'network.use', so the next test starts with the success answers.
afterEach(() => {
  network.resetHandlers()
})
