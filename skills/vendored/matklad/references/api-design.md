# API design

## Shape

- A public function shouldn't call another public function. Share a private helper instead, or the public one grows options only the internal caller wants. The exception is a shortcut that just chains public calls; it should call only public ones.
- When a function collects optional parameters, replace them with one named options object, and add a shortcut for the common case.
- An interface has two sides, its users and its implementors, and they want different shapes. Don't force both through the same construct.
- Pass a dependency or setting to the call that needs it, not into the object. Give each function only what it uses, not one global config or context. Then its dependencies are visible, tests need no fake app, and an unrelated config change can't break it.
  ```ts
  function sendInvoice(ctx: AppContext, order: Order)                    // reads ctx.mailer, ctx.config.currency
  function sendInvoice(mailer: Mailer, currency: Currency, order: Order) // says what it needs
  ```
- Resolve inputs once at the top (turn names into objects in `main`) and pass the resolved values down.
- Add an interface only when some code is generic over it. Keep specific names (`popMax`, `flatMap`) over one vague name a shared interface forces.
- Name construction by purpose (`fromKelvin`), not by argument shape.
- Make all fields of a type public or none. Data, where any combination is valid, is all public. A type whose fields must agree hides all of them.
- Give each kind of ID its own type, so two kinds can't be mixed.
- Make limits explicit. Cap output (a person can't use thousands of lines; stop and ask for a narrower query) and cap input.

Sources: [Pub Calls Pub](https://matklad.github.io/2026/10/29/pub-calls-pub.html), [Programming Aphorisms](https://matklad.github.io/2026/02/11/programming-aphorisms.html), [Diagnostics Factory](https://matklad.github.io/2026/02/16/diagnostics-factory.html), [CSDI](https://matklad.github.io/2020/12/28/csdi.html), [Vibecoding 2](https://matklad.github.io/2026/01/20/vibecoding-2.html), [Concrete Abstraction](https://matklad.github.io/2020/08/15/concrete-abstraction.html), [Perils of Constructors](https://matklad.github.io/2019/07/16/perils-of-constructors.html), [Binary Privacy](https://matklad.github.io/2022/05/29/binary-privacy.html), [Newtype Index](https://matklad.github.io/2018/06/04/newtype-index-pattern.html), [Window](https://matklad.github.io/2024/02/10/window-live-constant-time-grep.html)

## Errors

- Decide first how an error is used. If callers branch on it, expose a small, stable set of kinds. If it's only shown to a person, use one opaque error with a good message. Design the two separately.
- Don't wrap a dependency's errors in your own error type. Take the dependency's result as an argument, so the caller does the failing step.
- Low-level code lists every error case. High-level code uses one opaque error. Avoid mid-sized lists that keep changing.
- Ignoring an error should look louder than ignoring a value, so a function that later starts failing can't be silently ignored.
- Report problems through a set of functions (`errors.addBanned(file, offset)`), not a big union of payloads. Producers pass what they have, rendering lives in one place, and tests can capture the output.

Sources: [Study of std::io::Error](https://matklad.github.io/2020/10/15/study-of-std-io-error.html), [Error Codes for Control Flow](https://matklad.github.io/2025/11/06/error-codes-for-control-flow.html), [Second Error Model Convergence](https://matklad.github.io/2025/12/29/second-error-model-convergence.html), [Diagnostics Factory](https://matklad.github.io/2026/02/16/diagnostics-factory.html)

## Boundaries and protocols

- Design hard boundaries, between your code and code you don't own, with care. Keep every other seam easy to change.
- Put a few narrow boundaries in the system. Understanding a boundary should be enough to imagine what's below it.
- A wire protocol is a serialization format, not your internal model. Build the library first and put the protocol on top.
- Prefer requests that get responses over fire-and-forget notifications, and keep it possible to order changes against events.
- For state that changes over time, sync the state with subscriptions instead of polling.
- Keep wire formats boring, like newline-delimited JSON.
- Say which stability state an API is in: experimental, production but may change, or stable.

Sources: [Kafka versus Nabokov](https://matklad.github.io/2024/03/02/Kafka-vs-Nabokov.html), [Almost Rules](https://matklad.github.io/2022/07/10/almost-rules.html), [Why LSP?](https://matklad.github.io/2022/04/25/why-lsp.html), [LSP could have been better](https://matklad.github.io/2023/10/12/lsp-could-have-been-better.html), [Three-State Stability](https://matklad.github.io/2023/02/16/three-state-stability.html)
