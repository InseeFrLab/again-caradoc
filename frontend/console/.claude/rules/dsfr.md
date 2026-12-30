# DSFR, styles and MUI

The screens use three libraries together. react-dsfr gives the components of the DSFR. TSS-react writes our own
styles. MUI gives the components that the DSFR does not have, drawn with the DSFR's colors, font and shapes.

## Which component to use

- Take a component of react-dsfr first. Take a MUI component only when react-dsfr has none for the need, such as a
  field that completes what the user types. Write a component of our own last, and say which ones you looked at.
- Look for a react-dsfr component in the installed package, because the site that shows its components does not
  read as text. `node_modules/@codegouvfr/react-dsfr/` holds one `.d.ts` file per component, such as `Alert.d.ts`.
  That file lists the props, with a comment on each. A few components sit in a folder instead, such as `Header/`
  and `Modal/`.
- Import each component from its own path. react-dsfr exports it by name, and MUI as the default:

  ```tsx
  import { Button } from "@codegouvfr/react-dsfr/Button"
  import Autocomplete from "@mui/material/Autocomplete"
  ```

  Never import from the root, as in `import { Autocomplete } from "@mui/material"`: MUI's docs say that it slows
  the dev server.

## Styles

- A class of the DSFR goes through `fr.cx`, so a class that does not exist is a type error:
  `fr.cx("fr-container", "fr-my-6w")`.
- A style of our own is written with TSS, under its component, never in a `.css` file. It takes its values from the
  `fr` object, so it follows the light and the dark theme:

  ```tsx
  import { fr } from "@codegouvfr/react-dsfr"
  import { tss } from "tss-react"

  interface ProjectCardProps {
    isSelected: boolean
  }

  function ProjectCard({ isSelected }: ProjectCardProps) {
    const { classes, cx } = useStyles({ isSelected })

    return <div className={cx(fr.cx("fr-p-2w"), classes.root)}>...</div>
  }

  const useStyles = tss
    .withName({ ProjectCard })
    .withParams<{ isSelected: boolean }>()
    .create(({ isSelected }) => ({
      root: {
        backgroundColor: fr.colors.decisions.background.alt.blueFrance.default,
        border: isSelected ? `1px solid ${fr.colors.decisions.border.active.blueFrance.default}` : undefined,
        marginTop: fr.spacing("4v"),
        [fr.breakpoints.up("md")]: {
          marginTop: fr.spacing("8v"),
        },
      },
    }))
  ```

- Never write a color as a fixed value, such as `#000091`. A color of `fr.colors.decisions` changes with the theme,
  and a fixed value stays the same, so it becomes unreadable in the other theme.
- `cx`, which `useStyles` returns, joins several classes. `withParams` is only for a style that depends on a value.
- A component of react-dsfr or of MUI takes `className` for its outer element. Many react-dsfr components also take
  `classes`, for their inner parts, but not all of them: `Button` has none. Its `.d.ts` file says.
- If a TSS style does not win over the style of a MUI component, do not force it with `!important`. tss-react's docs
  give the solution: https://docs.tss-react.dev/troubleshoot-migration-to-muiv5-with-tss.md

## Links

- A react-dsfr component that holds a link takes it as props, in `linkProps` or a prop of the same kind, such as
  `homeLinkProps`. These props are the ones of the router's `Link`, because `src/dsfr.ts` registers it.
- A route of the app goes in `to`, so a path that does not exist is a type error. An outside address goes in
  `href`, and react-dsfr then opens it in a new tab:

  ```tsx
  <Button linkProps={{ to: "/" }}>Ouvrir le projet</Button>
  <Button linkProps={{ href: "https://www.insee.fr" }}>Site de l'Insee</Button>
  ```

## The styles file of the DSFR holds only what our code uses

The command `react-dsfr optimize-css` writes the DSFR's styles again, inside `node_modules`, with only the icons and
the components that our code uses. `package.json` runs it before its `dev`, `build` and `test` commands.

- After the first use of a react-dsfr component or of an icon, restart the dev server. Otherwise, the component
  shows without its styles, because the command ran before our code used it.
- For the same reason, run the tests with `make test` or `bun run test` after such a first use. A direct call of
  Vitest does not run the command.
- An icon is a name of the DSFR, such as `fr-icon-add-line`, or of Remix Icon, such as `ri-mail-download-line`. It
  goes in the `iconId` prop of a component, or in `fr.cx`.
- The command finds a component by its import, and an icon or a class by its name in our code. So write such a name
  in full, never from pieces: it does not find `fr-icon-${name}-line`.
- When the command still misses a component, name it in `package.json`, under `"react-dsfr"`, in
  `"additionalComponents"`.

## MUI

- `MuiDsfrThemeProvider`, in `src/app.tsx`, gives every MUI component the look of the DSFR, in both themes. So a
  MUI component needs no color, font or shape of its own.
- A component test renders `App` too, through `renderRoute`. So a MUI component has the same look in a test as in
  the app, and the test adds no provider of its own. `tests.md` describes `renderRoute`.
