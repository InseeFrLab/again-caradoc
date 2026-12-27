import { startReactDsfr } from "@codegouvfr/react-dsfr/spa"
import { Link, type LinkProps } from "@tanstack/react-router"
import type { JSX } from "react"

// Start the DSFR's own script, which runs the parts that need JavaScript, such as a menu or a dialog that opens.
// 'main.tsx' calls this for the app, and 'vitest.setup.ts' for the component tests. So a test runs the DSFR with the
// same settings as the app.
export function startDsfr(): void {
  startReactDsfr({
    // Light or dark as the browser asks, until the user chooses one in the display settings.
    defaultColorScheme: "system",
    // A DSFR component that holds a link, such as the header, renders it with the router's 'Link'. So a click on it
    // changes the page without loading the app again.
    Link,
  })
}

// Tell react-dsfr that its links take the props of the router's 'Link'. So the 'linkProps' of a DSFR component take a
// route of the app in 'to'. TypeScript checks that route as it does on 'Link' itself: a path that matches no route of
// the app, such as one with a typo, is an error at the type check, before the app runs.
declare module "@codegouvfr/react-dsfr/spa" {
  interface RegisterLink {
    Link: (props: LinkProps) => JSX.Element
  }
}
