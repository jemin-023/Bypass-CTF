# Paper Trail

**Category:** Web · **Points:** 250

## Challenge Overview

"Vantage Markets", a paper-trading demo at `https://16.178.198.97:8446/` (self-signed TLS). Stack: nginx → Node/Express + SQLite (node-sqlite3) + bcrypt + express-session (server-side, signed `connect.sid`; role is not in the cookie). The flag ("Internal deployment key") is at `GET /api/admin/flag`, served only to a session whose `role === "admin"`.

The 11 endpoints: `register, login, logout, me, stocks, positions, positions/open, positions/close, activate, activation-probe, admin/flag`.

## Initial Insight

The challenge hint — "everything you can do in the UI, you can also do with a slightly different request" — points at two places the UI never varies:

1. `register` quietly accepts a `role` field (mass-assignment), but a `role:"admin"` account is created `active=0` (the activation wall).
2. The UI's background poll always sends `activation-probe` with the literal `probe:'1=1'`. That `probe` value is concatenated straight into a SQL `WHERE … AND <probe>` clause — a blind SQL injection, and the way past the activation wall.

## Approach

1. Register an admin via the `role` mass-assignment.
2. Use time-based blind SQLi in `activation-probe` to extract that admin's `activation_token`.
3. Activate the account with the stolen token, log in as admin, read the flag.

## Exploit

1. **Register an admin** — `POST /api/register {username, email, password, role:"admin"}` → creates an admin with `active=0`.
2. **Time-based blind SQLi** in `POST /api/activation-probe` — the `probe` field lands in `WHERE … AND <probe>`. Using `CASE WHEN (<condition>) THEN <slow-query> ELSE 0 END` as a timing oracle, extract `users.activation_token` for the admin — 32 lowercase-hex chars: `c640b57cbf356517767629cd15d05a85`.
   - **Why it first looked inert:** early timing payloads used `WITH RECURSIVE`, which is a *syntax error* in this injection context, so they returned instantly and masked the bug. A syntactically valid heavy subquery (`SELECT COUNT(*) FROM users a, users b …`) produced an ~11 s delay; a differential / argmax oracle beat the shared box's load noise.
3. **Activate** — `POST /api/activate {username, token}` → `{activated:true}`.
4. **Login** (now `role:"admin"`) → `GET /api/admin/flag` → the flag.

## Decryption Script

Solved with scripted HTTP requests (register → timing-oracle extractor → activate → login → flag). The script is not included.

## Result

The "decoy" `activation-probe` endpoint was the intended injection point; the extracted token activates the mass-assigned admin, and `GET /api/admin/flag` returns the flag.

## Flag

`bypass{f5b39799929fb13f268d5c13}`
