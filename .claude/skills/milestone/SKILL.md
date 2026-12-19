---
name: milestone
description: Start, continue or finish a Triage Crew milestone (M2..M7) the iterative way. Use when asked to "start M2", "next milestone", "continue the roadmap", or to close a milestone.
---

# Work a milestone

Milestones are defined in `docs/spec.md` §2 and tracked in `docs/roadmap.md`. Work exactly one at a time.

## Start
1. Read `docs/roadmap.md` → "▶ Resume here", run `git status` and `make check`, and confirm which milestone is current. If the previous one still has unticked in-OpenBot checks, say so and ask whether to proceed.
2. Read the spec sections the milestone touches (§4 for the Bot, §5 for the tool contracts, §6–7 for OpenBot and security rules) and the ADRs.
3. Write a short plan in chat: the slice to build first, the tests that will state the behaviour, and the files to touch. Keep the slice end-to-end and small.

## Build (repeat per slice)
1. Write the failing test first. Prefer an HTTP-level contract test (`tests/support/agui.py` + an OpenBot-shaped fixture + `ScriptedModel`). Use table tests for pure rules.
2. Implement it, following AGENTS.md code rules (BotSpec, plain typed tools, decisions in code).
3. Run `make check` until it's green.

## Finish
1. Update `docs/roadmap.md`: tick the offline checks, and list the in-OpenBot checks for the person, with exact prompts to try.
2. Update `docs/architecture.md` if modules or flows changed, `docs/openbot-setup.md` if setup steps changed, and `CHANGELOG.md` under *Unreleased*.
3. Record any surprise as an ADR (`docs/decisions/0000-template.md`).
4. Update `docs/roadmap.md` → "▶ Resume here" (date, state, git state, next actions, open questions).
5. Report: what's verified offline, what the person must check in OpenBot, and the open questions. Don't claim the milestone is done until the person confirms the OpenBot checks.
