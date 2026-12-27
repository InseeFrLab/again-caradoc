import { fr } from "@codegouvfr/react-dsfr"
import { headerFooterDisplayItem } from "@codegouvfr/react-dsfr/Display"
import { Footer } from "@codegouvfr/react-dsfr/Footer"
import { Header } from "@codegouvfr/react-dsfr/Header"
import { SkipLinks } from "@codegouvfr/react-dsfr/SkipLinks"
import { createRootRoute, Outlet } from "@tanstack/react-router"
import { tss } from "tss-react"

export const Route = createRootRoute({
  component: RootLayout,
})

// The frame of every page: the header, the page of the route that matches the URL, and the footer.
function RootLayout() {
  const { classes } = useStyles()

  return (
    <div className={classes.root}>
      {/* Links for a person who uses the keyboard or a screen reader. They stay hidden until the Tab key reaches
          them, and they jump over the header. The RGAA and the DSFR require them on every page. */}
      <SkipLinks
        links={[
          {
            label: "Contenu",
            anchor: "#content",
          },
          {
            label: "Pied de page",
            anchor: "#footer",
          },
        ]}
      />
      <Header
        brandTop={
          <>
            République
            <br />
            française
          </>
        }
        homeLinkProps={{
          to: "/",
          title: "Accueil - Again Caradoc",
        }}
        serviceTitle="Again Caradoc"
        serviceTagline="Console d'administration"
        // The button that opens the display settings: light theme, dark theme, or the one of the system.
        quickAccessItems={[headerFooterDisplayItem]}
      />
      <main id="content" className={classes.main}>
        {/* The DSFR's container: it centers the page and gives it the same width as the header and the footer. */}
        <div className={fr.cx("fr-container", "fr-my-6w")}>
          <Outlet />
        </div>
      </main>
      <Footer
        id="footer"
        // No accessibility audit was done yet. The State's rule then asks for this mention. The value is a key of
        // react-dsfr, in English: the footer shows 'Accessibilité : non conforme'.
        accessibility="non compliant"
        // The same button as in the header, within reach at the end of a long page.
        bottomItems={[headerFooterDisplayItem]}
      />
    </div>
  )
}

const useStyles = tss.withName({ RootLayout }).create({
  // On a short page, the footer sits at the bottom of the window, with no blank space under it: the frame is at least
  // as tall as the window, and the page takes the height that is left. A long page is not held back: the frame grows
  // with it, and the window scrolls.
  root: {
    display: "flex",
    flexDirection: "column",
    minHeight: "100vh",
  },
  main: {
    flex: 1,
  },
})
