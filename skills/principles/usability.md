# Usability

Ask: can every user, and every developer calling the API, understand and use this in every state?

## Show every state

Why: a blank screen or a spinner forever looks broken, even when it isn't.

- **Missing loading, empty and error states**
  - Breaks: a blank screen while loading; a spinner forever on error; an empty table with no message.
  - Probe: what does this show while loading, when empty, and on failure?
  - Bad → good: `data ? <Table rows={data} /> : <Spinner />` → match `NotAsked | Loading | Failure(e) | Success(data)` exhaustively (Kris Jenkins' `RemoteData`), with an empty state for `[]`.
- **Mistimed validation errors**
  - Breaks: errors shown before the user typed anything; errors that never clear.
  - Probe: when does each error appear and disappear?
  - Bad → good: validate on every render → show errors by field state (pristine, touched, submitted).

## Work for everyone

Why: what one user can't reach, they can't use.

- **Non-semantic markup**
  - Breaks: keyboard and screen reader users can't reach it.
  - Probe: can this be used with keyboard only and with a screen reader?
  - Bad → good: `<div onClick={save}>` → `<button onClick={save}>`; ARIA only when HTML can't express it.
- **Lost focus**
  - Breaks: focus lost after closing a modal or after navigation.
  - Probe: where does focus go after this action?
  - Bad → good: close the modal and leave focus on `body` → return focus to the button that opened it.
- **Hardcoded locale**
  - Breaks: "1 items"; hardcoded date and number formats; layouts that break in right-to-left or with longer German strings.
  - Probe: does this string assume English grammar, a locale format or a text length?
  - Bad → good: `` `${n} items` `` → an ICU plural message; `date.toString()` → `Intl.DateTimeFormat(locale)` at render.
- **Untested browsers and devices**
  - Breaks: works on the developer's browser, fails on a user's phone.
  - Probe: has this run on the devices users actually have?
  - Bad → good: user-agent sniffing → feature detection, and testing on real target devices.

## Make errors consistent

Why: inconsistent errors get handled inconsistently, or not at all.

- **Inconsistent error contract**
  - Breaks: some endpoints return 200 with `{error}`, others 500 with HTML.
  - Probe: can a client handle every error from this endpoint the same way?
  - Bad → good: `200 { "error": "not found" }` → `404` with RFC 9457 Problem Details.
