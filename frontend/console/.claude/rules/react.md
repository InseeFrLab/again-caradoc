# React

- Do not write `useMemo`, `useCallback` or `memo`. The React Compiler runs at build time and already avoids
  computing a value or rendering a component again for nothing. So a hand-written one only adds code to maintain.
- The one exception comes from React's docs: a value listed in the dependencies of an effect. An effect runs again
  when one of its dependencies changed since the last render. An object or a function built during the render counts
  as changed each time, even with the same content. The compiler usually keeps such a value from one render to the
  next, but nothing guarantees it. So when the effect must not run again for nothing, wrap the value in `useMemo` or
  `useCallback`, and say why in a comment. Example: an effect opens a connection from an `options` object, so
  `useMemo` on `options` keeps it from opening a new connection at each render.
