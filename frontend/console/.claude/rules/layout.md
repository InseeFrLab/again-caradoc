# Layout

Oxfmt formats the code. This file settles one choice that it leaves to the author: how an object is laid out. The
aim is code that reads easily, and more lines are fine for that.

## Objects

- An object takes one entry per line. An entry is a key, or a spread such as `...options`. The back-end does the
  same, in `python.md`.

  ```tsx
  const useStyles = tss.withName({ RootLayout }).create({
    root: {
      display: "flex",
      flexDirection: "column",
    },
    main: {
      flex: 1,
    },
  })
  ```

- One case stays on one line: an object with one short entry, given as an argument of a call or as a prop.

  ```tsx
  screen.getByRole("link", { name: "Contenu" })
  <Button linkProps={{ to: "/" }}>Ouvrir le projet</Button>
  ```

- The options of a route are not that case: they take one entry per line even with one entry, as the router's docs
  write them.

  ```tsx
  export const Route = createFileRoute("/")({
    component: HomePage,
  })
  ```

- When unsure, use several lines.
- Put the first entry on its own line, after the `{`. Oxfmt keeps an object on several lines only then. Otherwise,
  it joins the entries on one line when they fit.
- No tool checks this rule, so check each object that you write or change.
- The rule is for an object that holds values, not for a type. It is not for an array, the arguments of a call, an
  import or a destructuring such as `const { classes, cx } = useStyles()` either: Oxfmt lays these out alone, and
  it removes a line break that you add there.
