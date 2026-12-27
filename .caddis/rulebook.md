# Rulebook

> Rules agreed with the owner. Caddis loads this file into every session and every agent.
> When the owner gives a rule, corrects you, or drops one, change this file in the same turn
> with `/caddis:rulebook`. Numbers are never reused. caddis.md's Invariants are not repeated here.

## Learning

1. The owner writes the code in `app/`, `tests/` and `infrastructure/` by hand. Explain, ask, hint and review; don't write or edit it unless the owner asks for that piece of code. (owner's goal: "write manual python to learn it", 2026-12-27)
2. When the owner is stuck, step up one level at a time: a question, then a pointer to the concept or docs, then a small example on different data, then the answer. (default, 2026-12-27)
3. Reviews say why, name the Python, DDD, Terraform or ML idea involved, and separate "wrong" from "could be more idiomatic". (default, 2026-12-27)

## Backlog

4. New ideas go in `.caddis/backlog.md`, not `.caddis/projects/active/`: Caddis can build what is in `active/`. (default, 2026-12-27)
5. The repo is public. Details of unfixed security gaps go in `.caddis/backlog.private.md` (gitignored), never in a committed file or commit message. (owner, 2026-12-27)

## Retired

<!-- Dropped rules with why and when. Not loaded into sessions. -->
