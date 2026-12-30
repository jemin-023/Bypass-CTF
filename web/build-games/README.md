# Build Games

**Category:** Web · **Points:** 100

## Challenge Overview

A small game-leaderboard web app. Logged-in players can view each other's public profiles; one staff account's profile is marked private.

## Initial Insight

Classic **IDOR**: the leaderboard links to every player's `/player/<id>` page except the private staff account, but the server does not actually check ownership or role when serving that page — it only hides the link.

## Approach

1. Log in with the demo account `priya / priya123`.
2. On the leaderboard, note that rank #4 `BuildGamesStaff` is marked `private` and is the only player with no clickable `/player/...` link. Player IDs 2–21 are all visible, so the missing one is **id 1**.
3. Request `/player/1` directly.

## Exploit

`GET /player/1` returns the staff card including its "🔒 Private vault" with the staff master code. No privilege check protects the object — the id is a direct, guessable reference, and only the UI link was hidden (`1d0r_pl4y3r_l0ck3r_1d_sw4p`).

## Decryption Script

Solved interactively in the browser (login as `priya`, request `/player/1`). No script needed.

## Result

The private staff vault is served to any authenticated user, exposing the flag.

## Flag

`BYPASS_CTF{1d0r_pl4y3r_l0ck3r_1d_sw4p}`
