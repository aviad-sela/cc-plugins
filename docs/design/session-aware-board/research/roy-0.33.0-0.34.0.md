# Roy's 0.33.0 and 0.34.0: what they mean for the session-aware board

Read on 2026-12-20 from Roy's main at 5ef9e67 (0.34.0). Line numbers are at that commit, under
`plugins/river-board/skills/board/`.

## What the releases brought

| Release | What | Files |
|---|---|---|
| 0.33.0 (969d663) | Codex CLI as a second agent; `board.py doctor`; `board.py init`; a second `SessionStart` hook; the claude.ai copy as page data; phone push | `agent.py`, `agent_codex.py`, `board_doctor.py`, `board_init.py`, `board_hooks.py`, `hooks/hooks.json`, `mirror.py`, `board_push.py` |
| 0.34.0 (5ef9e67) | Team boards, phase 2: cards shared read-only through the hub, a Private tick, a secret check, a team overview | `board_share.py`, `board_team.py`, `river_hub.py`, `board.html` |

## Architecture the design must follow

| # | Principle | Evidence |
|---|---|---|
| P1 | Everything agent-specific sits in one adapter per agent; the rest asks `agent.current()`. A test fails when another file names an agent's variables, folders or commands. | `agent.py:18` (`AGENTS = {"claude", "codex"}`), `tests/test_agent_guard.py`, reference.md "Agents" |
| P2 | Two ways a reply reaches a conversation: a waiter (Claude Code) or the hooks at session start, prompt and end of turn (Codex). "Listening" means a waiter only on Claude Code. | `agent_claude.py` `REPLIES_THROUGH_HOOKS = False`, `agent_codex.py:22` `= True`, `board_hooks.py` `start`/`prompt`/`stop` |
| P3 | The hooks are the board's sensor of conversations: each sighting (start, prompt, stop) is kept per agent conversation id in `.claude/board/hooks_seen.json`, the last 50. `doctor` and the Connection check read it. | `board_hooks.py:94` `seen()` posts `/api/seen` with `sid`, `event`, `agent`; `board_server.py:624` `note_hook`; `board_doctor.py:193` `session_report` |
| P4 | The server is a plain local store; the session owns its card's content, times included. | `board_server.py` (no time check but a parked card's `due`, line 557) |
| P5 | The team hub shares cards per person. A shared card carries no `owner` and no session name: sessions stay local to the board. | `river_hub.py:79` `CARD_KEYS`; `board_share.py` |
| P6 | Each pull request carries its changelog entry and version; the update dot announces it. | `CHANGELOG.md` header |

## Where the design is affected, and the gaps

| Design item | Today on 0.34.0 | Gap |
|---|---|---|
| D1 session record | The name-to-conversation map comes only from waiters: the waiter sends `claude_session=<agent id>` and the server keeps `claude_ids[session] = id` (`board.py:733`, `board_server.py:658`). Hook sightings carry the conversation id but no session name (`board_hooks.py:94`). | A Codex session has no waiter, so its name is never mapped; `doctor`'s per-session view names a conversation only when a waiter connected. The record should be one, keyed by conversation id: name, agent, folder, start, prompt, stop, waiter. The hooks already know the name (`server_of`, `board_hooks.py:80`). |
| D15, D11 a command on the wrong board | Unchanged: the board is found from the shell's folder. `doctor` checks the board found from its own folder. | Case W (a nearer pointer of another board) is still silent, and `doctor` run there reports that board as fine. |
| D10, D22 reconnect after a resume | The Claude Code start hook only records the sighting; the Codex start hook returns the board status and waiting replies to the conversation (`board_hooks.py:166`). | The Claude Code board line goes into the same `start()`. Still to test: whether a resumed Claude Code conversation acts on it before a message. |
| Relaunch after a restart (decision of 12-20) | `doctor`'s `session_report` lists conversations newest first with their sightings. No resume command is shown. | A sessions list with each session's folder and resume command, the command given by the adapter (P1). Claude Code: `claude --resume <id>`; Codex: not checked. |
| D9 a conversation without the hook | `doctor` reports "session-start hook not seen for this session" with the fix (`board_doctor.py:119`). | Mostly built; what is left is showing it per session on the page or the bar. |
| D3 move a card to another session | No command. | Unchanged. `owner` stays local (P5), so a move never reaches the hub. |
| D14, D23 versions | The server restarts on the newest `board.py` that runs; a waiter switches to new code at its next reply; skill text and hooks only after `/reload-plugins`. | Unchanged; the update-lifecycle question from W34 belongs here. |
| Team (0.34.0) | The overview lists a running or blocked card as stalled from `updatedAt` (`river_hub.py:722`). | Not a session gap; the times problem is W16.1's. |
