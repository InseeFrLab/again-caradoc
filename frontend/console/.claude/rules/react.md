# React

- Name a file in lower case, with dashes between the words, whatever it holds: `project-card.tsx` for a component,
  `use-projects.ts` for a hook. The names in the code do not change: `ProjectCard`, `useProjects`. Oxlint reports any
  other style. The file of a route follows the router instead, because its name gives the address of the page:
  `projects.$projectId.tsx`.
- Declare the props of a component in an `interface` named after it, above the component: `AppProps` for `App`,
  then `function App({ router }: AppProps)`. Never type the props inline, as in
  `function App({ router }: { router: RegisteredRouter })`, even for one prop, so every component reads the same
  way. Oxlint reports an object type written with `type`. It does not report inline props, so check them yourself.
- Do not write `useMemo`, `useCallback` or `memo`. The React Compiler runs at build time and already avoids
  computing a value or rendering a component again for nothing. So a hand-written one only adds code to maintain.
- The one exception comes from React's docs: a value listed in the dependencies of an effect. An effect runs again
  when one of its dependencies changed since the last render. An object or a function built during the render counts
  as changed each time, even with the same content. The compiler usually keeps such a value from one render to the
  next, but nothing guarantees it. So when the effect must not run again for nothing, wrap the value in `useMemo` or
  `useCallback`, and say why in a comment. Example: an effect opens a connection from an `options` object, so
  `useMemo` on `options` keeps it from opening a new connection at each render.
