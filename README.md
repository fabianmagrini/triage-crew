# Triage Crew

**A three-Bot PR review team for [OpenBot](https://github.com/CopilotKit/OpenBot).** It sorts a repo's open pull requests into **Ready to merge**, **Needs changes** and **Needs a human**, by actually running them, and never merges, approves or comments on anything itself.

Built on [Pydantic AI](https://ai.pydantic.dev) and served to OpenBot over [AG-UI](https://docs.ag-ui.com). It's also a learning project: each milestone exercises one more part of OpenBot's integration surface.

> **Status: M1 (Echo Bot).** Picking this up again? Start at [docs/roadmap.md → Resume here](docs/roadmap.md#-resume-here). The service, auth, AG-UI wiring and a diagnostic Bot are built and tested offline. The review team arrives milestone by milestone: see [docs/roadmap.md](docs/roadmap.md).

## How it will work

```
You ─► Product Manager ──message_bot──► Engineer ── clones and tests each PR on its OpenBot computer
            │  waits on the review store ◄── records facts; the server computes PASS / FAIL / BLOCKED
            ├──message_bot──► Reporter ── sheet artifact + Notion page
            └── review board in chat (generateSandboxedUi): Ready to merge · Needs changes · Needs a human
```

Design highlights (full spec in [docs/spec.md](docs/spec.md)):
- **Verdicts are computed in code** from raw check results, not left to model judgment.
- **Reviews live in a store**, not in memory, so a restart mid-review loses nothing.
- **Read-only toward GitHub.** Repo and PR text is treated as untrusted input.
- **Any model** Pydantic AI supports. The default is `anthropic:claude-opus-5-5`.

## Quick start (M1)

Requires Python 3.13 and [uv](https://docs.astral.sh/uv/).

```sh
make install
cp .env.example .env          # set BOT_KEY (openssl rand -hex 32), MODEL and its API key
make run                      # serves http://localhost:8000
curl localhost:8000/health
```

Then connect it in OpenBot: **Bots → New Bot → Pydantic AI**, address `http://localhost:8000/echo`, Key = your `BOT_KEY`. Step-by-step instructions and the M1 checks: [docs/openbot-setup.md](docs/openbot-setup.md).

`MODEL=test` (Pydantic AI's fake model) needs no key, but use it only for offline tests and `curl` checks. Don't connect OpenBot to it: it calls every tool OpenBot offers at once, with made-up arguments.

## Endpoints

| Route | Auth | Purpose |
|---|---|---|
| `GET /health` | open | Liveness and the list of Bot paths |
| `POST /<bot>` | Bot Key | AG-UI run endpoint (`/echo` today) |
| `GET /<bot>/capabilities` | Bot Key | What the endpoint declares to OpenBot |

## Development

| Command | What it does |
|---|---|
| `make check` | Lint, format check, `mypy --strict` and offline tests. This is what CI runs |
| `make test` | Offline tests: a scripted fake model and OpenBot-shaped requests, no network |
| `make test-live` | One real-model test (spends tokens) |
| `make format` | Apply formatting and safe lint fixes |

Docs: [architecture](docs/architecture.md) · [roadmap](docs/roadmap.md) · [testing](docs/testing.md) · [OpenBot setup](docs/openbot-setup.md) · [decisions](docs/decisions/) · [changelog](CHANGELOG.md)

### Working with coding agents

[AGENTS.md](AGENTS.md) holds the instructions every agent follows (`CLAUDE.md` points to it). Claude Code also gets:
- `.claude/settings.json`: pre-approved check commands, a prompt before anything that spends money or pushes, and `.env` blocked from reads.
- `.claude/hooks/format-python.sh`: formats each edited Python file.
- `.claude/skills/milestone` and `.claude/skills/add-bot-or-tool`: the iterative workflow for the next milestone and for adding Bots and tools.

## License

Not chosen yet.
