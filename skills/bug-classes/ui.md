# Bug classes: UI

Bug classes specific to user interfaces and client code. Use together with [general.md](general.md), which covers classes that apply everywhere.

Each entry gives **Breaks** (how it fails), **Probe** (a question to ask of the code) and **Fix** (the structural fix that removes the class).

---

## 1. Screen states

- **Missing loading, empty and error states**
  - Breaks: a blank screen while loading; a spinner forever on error; an empty table with no message.
  - Probe: what does this show while loading, when empty, and on failure?
  - Fix: model remote data as a sum type (`NotAsked | Loading | Failure(e) | Success(data)`, Kris Jenkins' `RemoteData`), and match it exhaustively.
- **Impossible UI state combinations**
  - Breaks: a modal open with no selected item; `isEditing` true on a deleted row.
  - Probe: which combinations of these state variables can't happen in the product but can in the code?
  - Fix: one sum type per screen or component state instead of several booleans.

## 2. Async data and ordering

- **Stale responses (out-of-order results)**
  - Breaks: a slow response for page 1 arrives after page 2 and overwrites it; typing fast in search shows results for an old query.
  - Probe: if responses arrive in a different order than requests, what does the user see?
  - Fix: key results by input and derive the view from `cache[currentInput]` (React Query/SWR query keys), so arrival order doesn't matter; or cancel previous requests (`AbortController`).
- **Duplicate fetching**
  - Breaks: three components each fetch the same resource.
  - Probe: how many times is this resource fetched per screen?
  - Fix: a shared cache keyed by input (request deduplication).
- **Optimistic update divergence**
  - Breaks: the client's optimistic state never reconciles with the server's.
  - Probe: what happens when the server response differs from the optimistic guess, or the request fails?
  - Fix: reconcile from the server response; roll back on failure; don't patch twice.

## 3. Sources of truth

- **Derived state stored in component state**
  - Breaks: `filteredItems` in state goes stale when `items` changes.
  - Probe: is any state computable from props, other state or the server cache?
  - Fix: derive during render (memoize if expensive); never copy props into state.
- **UI vs URL state**
  - Breaks: refresh or a shared link loses filters, tabs or pagination.
  - Probe: does the URL reproduce what is on screen?
  - Fix: the URL is the source of truth for navigational state.
- **Server state copied into client state**
  - Breaks: a global store holds a copy of server data that drifts.
  - Probe: is server data duplicated into a client store?
  - Fix: one server cache as the source; client state only for what the client owns.
- **Lifting state**
  - Breaks: two siblings each hold their own copy of shared state and disagree.
  - Probe: do two components hold state that should be the same?
  - Fix: lift state to the common parent (single owner); pass values down.

## 4. Lifecycle and effects

- **Effect leaks**
  - Breaks: listeners, intervals and subscriptions keep running after unmount.
  - Probe: does every effect that acquires something return its cleanup?
  - Fix: `useEffect` returns cleanup; `subscribe()` returns `unsubscribe`; `AbortController` for fetches.
- **Use after unmount**
  - Breaks: `setState` after the component is gone; navigating away mid-request.
  - Probe: what happens if the user leaves before this finishes?
  - Fix: tie async work to the component's lifetime (abort on cleanup).
- **Effect dependency bugs**
  - Breaks: a stale closure reads old props; a missing dependency means the effect never re-runs; an object dependency re-runs every render.
  - Probe: does this effect read anything not in its dependency list? Are dependencies stable?
  - Fix: complete dependency lists (lint rule); derive instead of syncing with effects; stable identity for dependencies.
- **Effects used to sync state**
  - Breaks: `useEffect(() => setB(f(a)), [a])` renders twice and can loop.
  - Probe: does an effect only set state from other state?
  - Fix: derive `b` during render.

## 5. Identity and rendering

- **Unstable keys**
  - Breaks: `key={index}` scrambles input state and animations on reorder or delete.
  - Probe: does this key survive insertion, deletion and reorder?
  - Fix: stable IDs from the data.
- **Unstable references**
  - Breaks: new objects or functions every render break memoization and trigger effects.
  - Probe: is a new object, array or function created each render and passed to a memoized child or effect?
  - Fix: stable identity (`useMemo`/`useCallback` where it matters), or restructure so it isn't needed.
- **Wasted renders**
  - Breaks: typing in one field re-renders the whole page.
  - Probe: what re-renders when this state changes?
  - Fix: move state down to where it's used; derive, don't store; memoize at boundaries.

## 6. User actions

- **Double submit**
  - Breaks: a double click creates two orders.
  - Probe: what happens if the user clicks twice, or presses Enter while a request is pending?
  - Fix: disable on submit plus an idempotency key the server honours.
- **Race between user actions**
  - Breaks: deleting an item while its edit is saving.
  - Probe: which actions can overlap, and what happens when they do?
  - Fix: model pending operations explicitly in state; serialize conflicting actions.
- **Lost input**
  - Breaks: navigating away or a re-render discards what the user typed.
  - Probe: what happens to unsaved input on navigation, refresh or remount?
  - Fix: keep form state above components that remount; warn on unsaved changes; persist drafts.

## 7. Forms

- **Client-only validation**
  - Breaks: the server accepts what the client would have rejected.
  - Probe: is every client check also enforced on the server?
  - Fix: the server is the authority; share the parser/schema between client and server.
- **Validation timing**
  - Breaks: errors shown before the user typed anything; errors that never clear.
  - Probe: when does each error appear and disappear?
  - Fix: explicit field states (pristine, touched, submitted).

## 8. Security (client)

- **XSS**
  - Breaks: user content rendered as HTML (`dangerouslySetInnerHTML`, `innerHTML`, `href="javascript:…"`).
  - Probe: can user-supplied text reach an HTML or URL sink unescaped?
  - Fix: framework escaping by default; `SafeHtml` types; sanitize at the one place raw HTML is allowed.
- **Client-side authorization**
  - Breaks: hiding a button is treated as a permission check.
  - Probe: does the server enforce everything the UI hides?
  - Fix: the UI only reflects permissions; the API enforces them.
- **Secrets in the bundle**
  - Probe: does any API key or secret ship to the browser?
  - Fix: secrets stay on the server; use a backend proxy.

## 9. Compatibility

- **Version skew**
  - Breaks: a tab opened before a deploy calls an API that changed.
  - Probe: does the old frontend still work against the new backend?
  - Fix: backwards-compatible APIs; detect new versions and prompt to reload.
- **Browser and device differences**
  - Fix: feature detection, testing on real target devices.

## 10. Locale and text

- **Internationalization**
  - Breaks: "1 items"; hardcoded date and number formats; layouts that break in right-to-left languages or with longer German strings.
  - Probe: does this string assume English grammar, a locale format or a text length?
  - Fix: ICU message formats; `Intl` APIs; locale applied only at render.
- **Time zones in display**
  - Breaks: a UTC date shown as the previous day for users west of UTC.
  - Probe: is this date shown in the user's zone, and is a calendar date treated as an instant?
  - Fix: store instants, format in the user's zone at render; keep calendar dates as dates.

## 11. Accessibility

- **Non-semantic markup**
  - Breaks: a `div` with `onClick` can't be reached by keyboard or screen reader.
  - Probe: can this be used with keyboard only and with a screen reader?
  - Fix: semantic HTML first (`button`, `label`, `nav`); ARIA only when HTML can't express it.
- **Focus management**
  - Breaks: focus lost after closing a modal or after navigation.
  - Probe: where does focus go after this action?
  - Fix: explicit focus handling on open, close and route change.

## 12. Performance

- **Bundle size**
  - Probe: what does this import add to the bundle?
  - Fix: code splitting, lazy loading, checking dependency size before adding.
- **Waterfalls**
  - Breaks: child fetches start only after parent fetches finish.
  - Probe: which requests wait on others unnecessarily?
  - Fix: fetch in parallel at the route level; prefetch.
- **Large lists**
  - Fix: virtualization, pagination.

---

## Sources

- Kris Jenkins: "How Elm Slays a UI Antipattern" (RemoteData)
- React docs: "You Might Not Need an Effect", "Lifting State Up", "Synchronizing with Effects"
- TanStack Query / SWR documentation (query keys, deduplication)
- OWASP: XSS prevention cheat sheet
- WAI-ARIA Authoring Practices
