import { MuiDsfrThemeProvider } from "@codegouvfr/react-dsfr/mui"
import { type RegisteredRouter, RouterProvider } from "@tanstack/react-router"
import { StrictMode } from "react"

interface AppProps {
  // The router whose pages 'App' shows: the one of the app, or one made for a test.
  router: RegisteredRouter
}

// Everything that the app renders. 'main.tsx' renders it for the app, and 'renderRoute' for a component test, each
// with a router of its own. So a test shows a page inside the same wrapping as the app.
export function App({ router }: AppProps) {
  return (
    // 'StrictMode' turns on React's extra checks during development. It does nothing in the built app.
    <StrictMode>
      {/* Gives every MUI component the colors, the font and the shapes of the DSFR. */}
      <MuiDsfrThemeProvider>
        {/* Renders the route that matches the address of the router. */}
        <RouterProvider router={router} />
      </MuiDsfrThemeProvider>
    </StrictMode>
  )
}
