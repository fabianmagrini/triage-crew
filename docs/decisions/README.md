# Architecture decision records

One file per decision that is hard to reverse or easy to forget: context, decision, consequences. Number them in order. Never rewrite an accepted ADR. To change one, add a new ADR that supersedes it and mark the old one *Superseded by NNNN*.

| # | Decision | Status |
|---|---|---|
| [0001](0001-pydantic-ai-with-ag-ui.md) | Pydantic AI with its AG-UI adapter, in `manage_system_prompt="client"` mode | Accepted |
| [0002](0002-bot-answers-arrive-as-user-messages.md) | Pass `bot-answer:` rows through as user messages (no folding), for now | Accepted, revisit at M4 |
| [0003](0003-no-server-side-conversation-state.md) | No server-side conversation state. Durable work state goes in a store | Accepted |

Template: copy `0000-template.md`.
