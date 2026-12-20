# Roadmap

## ▶ Resume here

*Keep this section current. Update it at the end of every session (see AGENTS.md, "Sessions").*

**Last updated:** 2026-12-20 · **Current milestone:** M1, code done, waiting for the person's in-OpenBot checks

**State**
- M1 is built: service, Bot Key auth, `/capabilities`, Echo Bot with `server_info`, `DEBUG_RUNS`. `make check` was green (54 passed, 1 live test skipped).
- Git: initial commit `11dff70` on `main`, pushed to `origin` (github.com/fabianmagrini/triage-crew), tracking `origin/main`. CI passed on that push.
- The project folder was moved after `.venv` was created, which broke its script shebangs (`make check` couldn't start mypy). Fixed by `rm -rf .venv && make install`. Do the same after any future move.
- Environment: `uv` 0.14.0 is installed via Homebrew (`/opt/homebrew/bin/uv`). `make install` and `make check` pass with it, and the format hook works.
- `.env` exists (`BOT_KEY` set, `DEBUG_RUNS=true`). Agents can't read it: a deny rule blocks that.
- **First OpenBot contact (2026-12-20), with `MODEL=test`:** Echo was created in OpenBot and the key check passed. The fake model called all 30 OpenBot tools plus `server_info` in one turn, and OpenBot showed an error (text not yet reported). Replayed offline, our service returns 200 for both runs with no error events. The docs no longer recommend `MODEL=test` with OpenBot. The person should check Echo's settings and apps didn't change (the fake model called `openbot-settings__*`).
- Facts from that run's `DEBUG_RUNS` line, to go into an ADR after the real-model run:
  - message ids: `standing-role:<bot id>` (system); working rules arrive as a **user** message `openbot:working-rules:<first message id>`, 22.9k chars; no `granted-tools:` message.
  - 30 tools, no `message_bot`.
  - `context`: one entry, "OpenBot person".
  - `forwardedProps`: includes `openbotHeldTools` (not in OpenBot's docs) and `openbotRun`. The tool round trip worked without returning `openbotRun`.

**Next actions, in order**
1. **Person:** report the OpenBot error text. Set a real `MODEL` and its key, restart `make run`, open a **new** Echo chat, and work through the M1 checklist below ([openbot-setup.md](openbot-setup.md) §2–4). Paste the `run bot=echo` lines.
2. **Agent:** record what the person reports. Tick the checklist, write an ADR for anything OpenBot sent that the spec didn't expect, and fix any bugs with regression tests.
3. Then start **M2** (Engineer alone) with the `milestone` skill. Answer spec §12 open questions 2 and 3 first (where the Engineer's computer runs, and which test repo with four smoke-test PRs).

**Open questions for the person:** spec §12 Q2–Q5 (Engineer computer location, test repo, whether the PM waits, which model). A license (README says "Not chosen yet").

---

We build **iteratively and incrementally**: one milestone at a time, each ending in something you can see working in OpenBot. A milestone is **done** only when its acceptance check passes **in OpenBot**, not only in tests. Full milestone definitions: [spec.md](spec.md) §2.

| # | Milestone | Status | Acceptance check |
|---|---|---|---|
| M0 | Run OpenBot locally, chat with a built-in Bot | ⏳ **you**: follow [openbot-setup.md](openbot-setup.md) §1 | A built-in Bot runs `uname -a` on its computer |
| M1 | Echo Bot over AG-UI with key auth | 🟡 **code done, offline-verified**. Waiting for the in-OpenBot check | See M1 checklist below |
| M2 | Engineer alone: GitHub read tools, test one PR | ⬜ | "Test PR #N" gives a correct verdict, clone deleted |
| M3 | SQLite review store, verdict rules in code | ⬜ | Restart mid-review, review still completes |
| M4 | Product Manager + `message_bot` handoff + wait | ⬜ | "Run this week's PR review" ends with all verdicts or a pending list |
| M5 | Board UI via `generateSandboxedUi` | ⬜ | Three lanes render, hostile titles render as text |
| M6 | Reporter: sheet artifact + Notion page | ⬜ | Both created, verdicts match the store |
| M7 | Weekly routine + deploy | ⬜ | Sunday routine runs unattended |

## M1 checklist

Offline (done, in CI):
- [x] One AG-UI endpoint per Bot. `/echo` exists.
- [x] Bot Key required on run and capabilities routes. An unauthenticated run never reaches the model.
- [x] OpenBot's role (system message) reaches the model (`manage_system_prompt="client"`).
- [x] The whole conversation reaches the model, including `bot-answer:` rows and working rules ([ADR 0002](decisions/0002-bot-answers-arrive-as-user-messages.md)).
- [x] An OpenBot tool call ends the run. The next run carries the result.
- [x] A server tool (`server_info`) runs in-process.
- [x] `DEBUG_RUNS` logs ids, roles and tool names, never content.
- [x] `/capabilities` declares `openbot.contextWindow`.

In OpenBot (to do, [openbot-setup.md](openbot-setup.md) §2–4):
- [ ] Echo connects through *New Bot → Pydantic AI*, and OpenBot accepts the address.
- [ ] Echo's replies start with "Echo here." (our instructions reach the model).
- [ ] Asked "what can you see?", Echo names its OpenBot role and offered tools. The `DEBUG_RUNS` log shows the same.
- [ ] "Is the service up?" makes Echo call `server_info`.
- [ ] "Run `uname -a`" goes through OpenBot's approval card, runs on Echo's computer, and Echo reports the output.
- [ ] A `bot-answer:` row from another Bot appears in the `DEBUG_RUNS` log (ask a built-in Bot that can message Echo, or defer to M4).
- [ ] Record anything surprising as an ADR or a note in this file.

## Deferred (decide when the milestone needs it)

- `openbot.clientExecutedTools` capability: declare it once we've confirmed the adapter never answers OpenBot's tools itself (M2).
- Run on OpenBot's own models (`openbot.modelGateway`, spec §6.2): stretch, after M7. `dispatch_request(model=...)` supports a per-run model.
- Folding `bot-answer:` rows into quoted data: revisit at M4 ([ADR 0002](decisions/0002-bot-answers-arrive-as-user-messages.md)).
- Open questions 2–4 in [spec.md](spec.md) §12 (where the Engineer's computer runs, test repo, whether the PM waits).
