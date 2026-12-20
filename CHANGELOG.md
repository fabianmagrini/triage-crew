# Changelog

All notable changes to this project. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow milestones until 1.0.

## [Unreleased]

### Fixed
- Docs no longer suggest connecting OpenBot to `MODEL=test`. The fake model calls every OpenBot tool at once, including ones that ask for secrets or change settings. `docs/openbot-setup.md` now warns against it, and adds `curl` checks that need no model.

## [0.1.0] - 2026-12-20 (M1: Echo Bot)

### Added
- FastAPI service with one AG-UI endpoint per Bot via Pydantic AI's `AGUIAdapter` in `manage_system_prompt="client"` mode (ADR 0001).
- Bot Key auth (Bearer or bare, constant time) on every Bot route. `/health` is open.
- `GET /<bot>/capabilities` declaring `openbot.contextWindow`.
- Echo, a diagnostic Bot, with the `server_info` server-side tool.
- `Settings` from the environment, which fails fast on a missing key, a bad model or a missing provider key.
- `DEBUG_RUNS`: content-free run summaries.
- `safe_tool` / `tool_error`: tools report failures as data.
- Offline contract tests with a scripted fake model. A live test behind `TRIAGE_CREW_LIVE=1`.
- Docs: spec, architecture, roadmap, OpenBot setup, testing, ADRs 0001–0003. `AGENTS.md` for coding agents. CI workflow.
