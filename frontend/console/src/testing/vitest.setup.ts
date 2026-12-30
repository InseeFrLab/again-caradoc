// Vitest runs this file in the browser before each file of component tests. A component test does not go through
// 'index.html' and 'main.tsx', so this file does what both do for the DSFR. Without it, a DSFR component has no
// styles in a test, its link to a route is not a link, and its menu or its dialog does not open.

// The styles of the DSFR, the file that 'index.html' links.
import "@codegouvfr/react-dsfr/main.css"
import { startDsfr } from "../dsfr"

startDsfr()
