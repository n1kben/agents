# Security

Ask: who could send this, and who is allowed to see it? A hole can be patched; whatever went through it before can't be taken back.

## Never treat input as code

Why: plain strings that can't reach a dangerous sink can't become code.

- **Injection**
  - Breaks: a search box pasted into SQL; an uploaded filename passed to a shell.
  - Probe: can a request string reach a query, shell, template or `eval` without parameters?
  - Bad → good: `` db.query(`… WHERE name = '${q}'`) `` → `db.query("… WHERE name = $1", [q])`; `exec("convert " + name)` → `execFile("convert", [name])`.
- **Cross-site scripting (XSS)**
  - Breaks: user content rendered as HTML runs a script.
  - Probe: can user text reach an HTML or URL sink unescaped?
  - Bad → good: `el.innerHTML = comment` → `el.textContent = comment`; `href={userUrl}` → `href={safeUrl(userUrl)}` that only allows `http(s):`.
  - Unless: raw HTML is truly needed. Then sanitize it in the one place it's allowed, into a `SafeHtml` type.
- **Mass assignment**
  - Breaks: a client sets `role: "admin"` because the handler copies the whole body into the model.
  - Probe: can the client set fields it shouldn't?
  - Bad → good: `User.update(req.body)` → `User.update(parseProfileInput(req.body))` with only `name` and `email`.
- **Server-side request forgery (SSRF)**
  - Breaks: a user-supplied URL makes the server call internal services.
  - Probe: does the server fetch any URL a client gives it?
  - Bad → good: `fetch(req.body.webhookUrl)` → check the host against an allowlist and block internal address ranges first.
- **Unsafe deserialization**
  - Breaks: deserializing untrusted input builds objects that run code.
  - Probe: is untrusted input turned into native objects?
  - Bad → good: `pickle.loads(body)` → `Schema.parse(JSON.parse(body))`.
- **Cross-site request forgery (CSRF)**
  - Breaks: another site submits a form that the user's cookies authorize.
  - Probe: can a cross-site request change state using only cookies?
  - Bad → good: `Set-Cookie: session=…` → `Set-Cookie: session=…; SameSite=Lax`, plus the framework's CSRF tokens.

## Authorize every read and write on the server

Why: anyone can call the API directly, so being logged in isn't permission.

- **Broken access control** (OWASP #1)
  - Breaks: changing `/orders/123` to `/orders/124` returns someone else's order.
  - Probe: where is authorization checked, and can any path skip it?
  - Bad → good: `Order.find(id)` plus a check in each handler → `Order.findForUser(id, caller)` that scopes the query.
- **Client-side enforcement**
  - Breaks: hiding a button counts as a permission check; the server accepts what the client would have rejected; a delete the UI blocks still works through the API.
  - Probe: does the server enforce everything the UI hides or validates?
  - Bad → good: `{canDelete && <DeleteButton/>}` alone → the same check in the delete endpoint; validation only in the form → one schema shared by client and server.
- **Excessive privilege**
  - Breaks: a leaked service token can do far more than the service ever needed.
  - Probe: what can these credentials do beyond what this service needs?
  - Bad → good: one admin key for every service → a scoped token per service.
- **Unrestricted resource consumption**
  - Breaks: one client exhausts capacity or brute-forces a login.
  - Probe: what stops a client calling this 10,000 times a second?
  - Bad → good: an open `POST /login` → a limit per client and per account, with backoff.

## Expose only what's meant to be seen

Why: a leak can't be recalled, and it almost never happens on purpose.

- **Excessive data exposure**
  - Breaks: the response serializes the whole entity, including internal or sensitive fields.
  - Probe: which fields does this response contain, and which were meant to?
  - Bad → good: `res.json(user)` → `res.json(toPublicUser(user))` with an explicit response type.
- **Sensitive data exposure**
  - Breaks: an access token in an error log; an email address in an analytics event.
  - Probe: what does logging or serializing this object print?
  - Bad → good: `token: string` → `token: Secret<string>` that prints as `[redacted]`; log every field → log an allowlist.
- **Secrets in the bundle**
  - Breaks: an API key ships to the browser, where anyone can read it.
  - Probe: does any key or secret end up in client code?
  - Bad → good: `fetch(api, { headers: { key: PUBLIC_API_KEY } })` → call your backend, which holds the key.

## Pin what you depend on

Why: whatever you install runs with your permissions.

- **Supply chain attack**
  - Breaks: a compromised or renamed package runs in your build or app.
  - Probe: can an install pull a version nobody reviewed?
  - Bad → good: `"lib": "^2.0.0"` with no lockfile → a committed lockfile and pinned versions, plus an SBOM.
