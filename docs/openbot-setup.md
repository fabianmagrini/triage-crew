# OpenBot setup (M0 and M1)

Step by step: run OpenBot, run this service, connect Echo, and check what OpenBot sends. OpenBot's own docs are the authority. Where this page and OpenBot disagree, OpenBot wins, so update this page.

## 1. M0: run OpenBot

Either:
- **OpenBot Desktop** (simplest). Download it from open.bot, install it, add a model in setup, then open a chat with a built-in Bot.
- **From source**: clone `CopilotKit/OpenBot` and follow its README's *Run from source* section (`scripts/start.sh`).

**Check:** ask the built-in Bot to run `uname -a` on its computer. Approve the card. It reports the output.

## 2. Run Triage Crew

```sh
make install                 # creates .venv from uv.lock
cp .env.example .env         # then edit .env:
#   BOT_KEY=$(openssl rand -hex 32)
#   MODEL=anthropic:claude-opus-5-5 and ANTHROPIC_API_KEY=...   (not MODEL=test: see the warning below)
#   DEBUG_RUNS=true            (recommended for M1)
make run
curl localhost:8000/health   # {"ok":true,...,"bots":["/echo"]}
```

> **Don't connect OpenBot to `MODEL=test`.** Pydantic AI's fake model calls *every* tool it is offered, all in one turn, with made-up arguments. In OpenBot that means about 30 real tools at once, including `computer_request_secret`, `computer_request_sign_in`, `report_refusal` and `openbot-settings__update_bot_apps`. It also fills the conversation with junk tool results, and OpenBot may show an error. Use `MODEL=test` only for offline tests and the `curl` checks below. Connect OpenBot only with a real model. (Found in M1 on 2026-12-20.)

Check the service from a terminal before involving OpenBot (no model call is made):

```sh
curl localhost:8000/health                                        # open
curl -H "Authorization: Bearer <BOT_KEY>" localhost:8000/echo/capabilities   # {"custom":{"openbot.contextWindow":…}}
curl -i localhost:8000/echo/capabilities                          # 401: the key check works
```

OpenBot Desktop can reach `http://localhost:8000`. OpenBot running in a browser or on a cluster can't reach your laptop. Deploy first (M7), or run OpenBot locally.

## 3. Connect Echo

1. In OpenBot: **Bots → New Bot**, name it **Echo**.
2. **Bring your own agent / Connect a custom agent →** choose **Pydantic AI**.
3. **Agent address:** `http://localhost:8000/echo`
4. **Key:** your `BOT_KEY`. Either the bare key or `Bearer <key>` works.
5. **Create Bot.** OpenBot checks that the agent answers before it creates the Bot.

The service answers OpenBot's `GET /echo/capabilities` with `openbot.contextWindow`.

## 4. M1 checks

Open a chat with Echo and try each one. Watch the `make run` terminal: with `DEBUG_RUNS=true` each run logs a line like
`run bot=echo {"messages":[{"id":"standing-role:…","role":"system",…}],"tools":["computer_run_command",…],…}`.

| Ask Echo | Expect |
|---|---|
| "Hi" | The reply starts with **"Echo here."** |
| "What can you see?" | Its OpenBot role, the OpenBot tools it was offered, and the number of earlier messages. They match the log line |
| "Is the service up?" | It calls `server_info`, then reports the version and UTC time |
| "Run `uname -a`" | An approval card (depending on your *Ask before* setting), then the output from Echo's computer. Two runs appear in the log: the call, then the run carrying the result |

Tick the M1 checklist in [roadmap.md](roadmap.md). Write down anything unexpected, such as message ids, extra system messages or context entries, as an ADR or a roadmap note. That is the point of M1.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| OpenBot can't create the Bot | Wrong address (it needs `/echo`), service not running, or OpenBot can't reach localhost (browser or cluster OpenBot) |
| 401 in the service log | The Key field doesn't match `BOT_KEY` |
| The reply doesn't start with "Echo here." | The model ignored instructions (try again or use a stronger model), or the request didn't carry them. Check the log |
| Startup error `Cannot build Bot 'echo'` | The provider key for `MODEL` is missing in `.env` |
| An error in OpenBot, with dozens of tool calls in one turn | The service is running `MODEL=test`, whose fake model calls every tool OpenBot offers. Set a real model, restart, and start a **new** chat (the old one keeps the junk tool results). Check that the Bot's settings and apps didn't change |
