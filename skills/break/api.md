# Breaking an API

- **Data:** the worst real values for every input: missing, null, zero, huge, wrong type, unknown fields, other languages, money, and dates across time zones.
- **Access:** other users, other tenants, lower roles, expired tokens, and fields the caller shouldn't set or see.
- **Concurrency:** the same request many times at once, and two users changing the same thing.
- **Interruptions:** retries after a timeout, dying mid-write, and webhooks or messages arriving twice or out of order.
- **Volume:** huge payloads, many rows, and data changing between pages.
- **Dependencies:** the database and third parties being slow, failing or down.
- **Old clients:** the clients already out there, and values they don't know.

Try it against the running server. Proof is the commands you ran, what they returned, and what got stored, so the user can run them again.
