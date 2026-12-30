import { MuiDsfrThemeProvider } from "@codegouvfr/react-dsfr/mui"
import { type QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { type RegisteredRouter, RouterProvider } from "@tanstack/react-router"
import { StrictMode } from "react"

interface AppProps {
  // The router whose pages 'App' shows: the one of the app, or one made for a test.
  router: RegisteredRouter
  // The client that the hooks of TanStack Query use: the one of the app, or one made for a test.
  queryClient: QueryClient
}

// Everything that the app renders. 'main.tsx' renders it for the app, and 'renderApp' for a component test, each
// with a router and a query client of its own. So a test shows a page inside the same wrapping as the app.
export function App({ router, queryClient }: AppProps) {
  return (
    // 'StrictMode' turns on React's extra checks during development. It does nothing in the built app.
    <StrictMode>
      {/* Gives every MUI component the colors, the font and the shapes of the DSFR. */}
      <MuiDsfrThemeProvider>
        {/* Gives the query client to every hook that calls an API. */}
        <QueryClientProvider client={queryClient}>
          {/* Renders the route that matches the address of the router. */}
          <RouterProvider router={router} />
        </QueryClientProvider>
      </MuiDsfrThemeProvider>
    </StrictMode>
  )
}
