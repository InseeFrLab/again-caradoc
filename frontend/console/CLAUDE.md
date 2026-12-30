# Console front-end

The console front-end is the app of the administrators. In it, an administrator manages a project: its sources, the
review of what changed, the acquisitions and the publications. It calls the Control API, and asks the Jobs API for
the progress of each job. The root `CLAUDE.md` describes the platform and its vocabulary.

## Stack

- React 19 with the React Compiler, TypeScript, Vite, and TanStack Router with file-based routes.
- TanStack Query for the calls to the APIs. orval generates its hooks and their types from the OpenAPI schema of each
  API, and MSW answers in place of the APIs in the component tests. `.claude/rules/api-calls.md` and
  `.claude/rules/tests.md` hold the rules.
- TanStack Table for the tables. It is decided, and gets installed with the first screen that needs it.
- The French State design system (DSFR), and MUI for the components that it does not have: see "Design system"
  below.
- bun installs the packages. So run a package's command with `bunx --no-install`, from `frontend/console`, never
  with `npx` or `npm`: `npx` downloads a missing package without asking.

TanStack Intent is a command-line tool that lists and loads skills. A skill is a short guide that the authors of a
library ship inside their package, to tell a coding assistant how to use it: the right patterns and the common
mistakes. So a skill matches the installed version. Intent writes the "Skill Loading" section below, so never edit
it by hand. Run its commands from `frontend/console`, because from the repo root they find no skill.

<!-- intent-skills:start -->
## Skill Loading

Use the repository’s installed Intent. If it is unavailable, report the missing dependency instead of downloading a replacement.
Before editing files for a substantial task:
- Run `bunx --no-install --package @tanstack/intent intent list` from the workspace root to see available local skills.
- If a listed skill matches the task, run `bunx --no-install --package @tanstack/intent intent load <package>#<skill>` before changing files.
- Use the loaded `SKILL.md` guidance while making the change.
- Monorepos: when working across packages, run the skill check from the workspace root and prefer the local skill for the package being changed.
- Multiple matches: prefer the most specific local skill for the package or concern you are changing; load additional skills only when the task spans multiple packages or concerns.
<!-- intent-skills:end -->

## Docs to read first

The root `CLAUDE.md` says to read a library's current docs before using it. What you remember of a library may be
older than its installed version, so its docs win. For the console front-end:

- React: https://react.dev/llms.txt lists every page. A page reads as Markdown at its address plus `.md`. React's
  own lists of mistakes are the pages "You Might Not Need an Effect" and "Rules of React".
- TanStack Router: the skills of the "Skill Loading" section above. Each skill has a "Common Mistakes" section.
- TanStack Query: https://tanstack.com/llms.txt lists the TanStack docs. A page reads as Markdown at its address plus
  `.md`, such as https://tanstack.com/query/latest/docs/framework/react/overview.md. Its package ships no skill.
- orval: https://orval.dev/llms.txt lists every page. A page reads as Markdown at its address plus `.md`.
- MSW: https://mswjs.io/guides/best-practices/ comes first. The site gives no Markdown, but the source of its pages
  does, such as
  https://raw.githubusercontent.com/mswjs/mswjs.io/main/src/content/guides/best-practices/structuring-handlers.md.
  `.claude/rules/tests.md` names two places where these docs do not match the installed version.
- react-dsfr: https://react-dsfr.codegouv.studio/llms.txt lists every page. A page reads as Markdown at its address
  plus `.md`.
- TSS-react: https://docs.tss-react.dev/llms.txt lists every page. A page reads as Markdown at its address plus
  `.md`.
- MUI: https://mui.com/material-ui/llms.txt lists every page, each at an address that ends in `.md`.
- The DSFR itself: https://www.systeme-de-design.gouv.fr/

## Design system

The screens use the French State design system (DSFR) through the library `react-dsfr`. Their own styles are
written with TSS-react, which react-dsfr's docs recommend. MUI gives the components that the DSFR does not have,
and react-dsfr gives them the colors, the font and the shapes of the DSFR.

- The components of react-dsfr are shown at https://components.react-dsfr.codegouv.studio/. That site does not read
  as text, so `.claude/rules/dsfr.md` says where to read them in the installed package.
- Before writing a component, look for one that exists: in react-dsfr first, then in MUI. Write a new component only
  when none fits, and say which ones you looked at.
- `.claude/rules/dsfr.md` holds the rules: which component to use, styles, links, and the command that prepares the
  DSFR's styles.

## Accessibility

A public body's web app must meet the RGAA, the State's accessibility standard, and this covers an internal app too
(https://accessibilite.numerique.gouv.fr/). Oxlint already reports what it can see in the code, such as an image
without `alt`, or a click handler on a `div`. No tool checks the rest, so for each screen:

- Every action works with the keyboard alone, in an order that follows the page, and the element that has the focus
  stays visible.
- Every form field has a label, and the text of a button or a link says what it does: "Publier le projet", not
  "Cliquez ici".
- Headings give the structure of the page, and a piece of information never relies on color alone.

## Rules

The rules of the console front-end sit in `frontend/console/.claude/rules/`, one file per topic. Oxlint and
TypeScript already report most mistakes, so a rule file holds only what no tool checks.

## Looking at a running page

Playwright has a command-line tool made for coding assistants (https://playwright.dev/agent-cli/introduction). It
drives a browser from the terminal, one command per call, and the browser stays open between two calls. So you can
open a page of the running console front-end, read its content, click and take a screenshot. The tool ships inside
the installed Playwright packages, with a skill, `playwright-cli`, that lists its commands.

The skill's text names the command `playwright-cli`, and offers `npx` or a global install in its place. None of
them is needed: call the tool as `bunx --no-install playwright cli <command>`, from `frontend/console`, and
download nothing.

Three commands of this tool matter here:

- `open <address>` starts a browser on a page. The console front-end must be running first, and the services too
  for a page that calls an API. The root `Makefile` has the targets.
- `snapshot` prints the content of the page as text, one line per element, as in `button "Valider"`. `open` saves
  one too, in a file, but that one is sometimes empty, although the page is fine. So run `snapshot` before
  concluding that a page is blank.
- `close` stops the browser. End with it, so no browser keeps running. Stop the dev server and the services too
  when you started them yourself, and leave them running otherwise.

## Before saying: 'it is done'

- After any change to the console front-end, run `make check` from the repo root. It needs nothing running.
- Run `make test-e2e` too when the change touches a screen that an end-to-end test covers, or adds such a test.
- For a change that a user can see, look at the page with the skill `playwright-cli`: the snapshot shows the content,
  and a screenshot shows the layout. Then say what you saw. Never report a screen as working from its code alone.
- A test that was written but never run does not count.
