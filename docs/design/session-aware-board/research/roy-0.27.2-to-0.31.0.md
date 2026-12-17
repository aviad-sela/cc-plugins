# Roy's river-board 0.27.2 → 0.31.0, and what it means for this design

Range `9870a1c..9902c39` on `upstream/main` (roy651/cc-plugins), six commits, 2026-12-17. Read on 2026-12-17 in the
worktree `cc-plugins-worktrees/session-aware-board` after merging upstream/main (merge `ce39a16`): commit messages,
`git show --stat`, `CHANGELOG.md`, the `SKILL.md` and `docs/reference.md` diffs, and the changed code read by range.
Roy's new test files were run from `plugins/river-board/` with `python3 -m unittest discover -s tests -p <file>`:
test_team 23, test_hub 18, test_agent_guard 4, test_digest 22, test_updates 15, test_agent_claude 10 tests, all OK.
Line numbers below are at `9902c39`.

## The commits

### c07653a — 0.28.0: sub-cards under their parent, narrow split list, dimmed parked cards, full text in place

- **What it does.** A child card (W57.1) shows as a chip on its parent's row (number and state, at most five; a
  click opens it). The split view's list narrows to 56 px, in three steps down to the bare number. Parked and done
  cards are dimmed. With Full text on (now the default) a turn's terminal text replaces Claude's lines of that turn
  in the Chat tab, the lines folded under it.
- **How.** Page only: `board.html` (+226 lines), `docs/reference.md`, one `SKILL.md` line. No new data.

### aa8b3a8 — merge

Brings our PR #3 (pinned tables, `pinTableMarkdown` in `board.html`) into Roy's line. No other content.

### aca4d06 — 0.29.0: update dot, changelog, Explain with a choice

- **What it does.** A dot by the settings button says an update waits, with the most urgent of three reasons:
  reload this page, type /reload-plugins in your sessions, or a newer version is published (`board.html`
  `updateState`, 2893–2905). What's new lists each version's lines. Once a day the server reads the published
  version from GitHub (plugin option `check_updates`, default on). Explain asks nothing until you choose, and a
  selection gets its own "?".
- **How.** New `board_updates.py` (GitHub raw GET, cache `published.json` in the river-board folder); new
  `CHANGELOG.md` with a release rule (`SKILL.md` "Releases": a PR adds lines under `## Unreleased`, the merger bumps
  the version; a test fails when plugin.json's version has no heading). Server: `/api/changelog`, `published` in
  the ping, `highest_install` (board_server.py). The SessionStart hook records the option off as
  `check_updates_off`.
- **For us.** Our PR branches now add a CHANGELOG line under `## Unreleased` and leave plugin.json to the merger.
  This replaces the fork rule "our PR branches bump plugin.json" for upstream PRs.

### 46bcdc5 — 0.30.0: one adapter for Claude Code, morning digest, archive button

- **What it does.** Nothing visible from the adapter. A done card gets an archive button. A recurring card
  "Morning digest", made once on every board, gets a result card each morning (09:00 in the machine's zone) with
  unread cards, open asks, today's due cards and stalled cards. The board's server writes it, with no session up.
  `board.py digest [--since] [--format md|json]` prints the same.
- **How.** `agent.py` picks the adapter (`RIVER_BOARD_AGENT`, default `claude`); `agent_claude.py` holds every
  Claude Code coupling: `session_id()` (17, from `CLAUDE_CODE_SESSION_ID`), `project_dir()` (23),
  `plugin_option()` (28), `river_board_folder()` (34, `~/.claude/river-board`), installs and marketplaces,
  `hook_session()` (136, the hook's session id and `CLAUDE_PROJECT_DIR` or its cwd), `turn_from_hook()` (142),
  Explain's `claude` command. `tests/test_agent_guard.py` fails when any other file contains `CLAUDE_`,
  `~/.claude`, a `.claude` path other than `.claude/board` and `.claude/board.json`, `installed_plugins`,
  `transcript_path` and similar (test_agent_guard.py:24–34). The digest is `board_digest.py`; the server runs cards
  with `repeat.by: "server"` (board_server.py:273, 1068; board.py:401).
- **For us.** Any wave 1 code that reads the session id, the boards registry or a hook's input must go through
  `agent.current()`: the guard test fails otherwise.

### 9dca338 — 0.30.1: archive button always shown

Page only: the done card's archive button shows without hover and in the split list.

### 9902c39 — 0.31.0: team boards with a hub, notes as incoming cards, move a card under another

- **What it does.**
  - *Move under.* "Move under..." on a card, or `board.py move-under <card> <parent>`: the card takes the parent's
    number (W57 becomes W20.7) and shows "was W57"; its children follow. The only case where a number changes.
  - *Team, phase 1.* A hub run once for the team on a shared machine (the VM over the VPN) knows the members and
    carries notes between their boards. A person joins with a one-time invite link (`board.py team join <link>` or
    the new Team view). "Send to..." on a card sends a note to some members or all, optionally FYI. The note lands
    on each recipient's board as a card in a new state `incoming`, at the top with the cards that need you; the
    recipient takes it (optionally under one of their cards), replies to the sender or all, or finishes it with an
    answer. The sender gets a tracking card (state `blocked`) under the card it sent from, showing who took,
    answered and finished; it moves to done when all are done. The Team view lists members with time zone and
    presence: online (board connected and a page open in the last 5 min), idle (connected, no page), away.
- **How.**
  - `board_cards.py` (new, 98 lines): `next_sub`, `last_sub_write`, `move_under_writes` (58): one batch pinned on the
    card, its children and both parents. `owner` is not touched: moving under is renumbering, not a session move.
  - `river_hub.py` (new, 670 lines): `serve`, `invite`, `remove`, `members`. Data folder: `team.json`,
    `members/<id>.json`, `invites/`, `notes/`, `events/<id>.jsonl` per member with a sequence number,
    `clients/<id>.json` (idempotent POSTs for 30 days), `removed/` tombstones. Tokens stored as SHA-256 only. A
    member id is made from the name, with `-2`, `-3` when taken (`member_id_for`, 102).
  - `board_team.py` (new, 670 lines): the board server's `TeamLink`, one event stream to the hub (receiver) and an
    outbox sender, backoff 1–60 s. Files in `.claude/board/` (owner-only, git-ignored): `team.json`
    `{hub, memberId, name, role, token, team, joinedAt}`, `team_state.json`, `outbox.json`,
    `team_quarantine.jsonl`. Card ids fixed by the note: `note-<id>`, `track-<id>`, `reply-<id>`.
  - Data model: card state `incoming`; card field `team {noteId, role, from, to, fyi, status}`; item `askedBy:
    "team"`; talk `who: "team"` with `by {id, name}`. `owns()` returns False for an incoming card, so no waiter wakes
    for it and `check`/`status` leave it out (board.py:375–380). Once taken, it is a card of the home session.
  - Server: `/api/team/*` (info, invites, join, leave, invite, send, reply, take, done); a card moving to done
    tells the hub (board_server.py:433). `board.py team ...` and `move-under` commands (board.py:1735, 1737).
- **What it provides, and what is not finished.** Notes between people's boards with tracking, presence, and a
  hub that survives disconnects (numbered events, replay after Last-Event-ID, outbox with client ids). Phase 1 by
  Roy's own words: "Shared cards, an overview of the team's boards and stats come later" (reference.md:462–463);
  event logs are not trimmed (469–470); plain HTTP, VPN only, TLS needed before outside members (526). The tests
  pass. The identity is per board, not per person: `team.json` lives in one board's folder, so a person with two
  boards joins twice and gets two members (`aviad`, `aviad-2`). Presence means "a board's server is connected and a
  page is open", not "a session listens".

## How this affects W9

| Decision | Roy's change | Effect | Evidence |
|---|---|---|---|
| D1 session record, keep `claude_ids.json` | The waiter still sends its id; the server still keeps one id per name in `claude_ids.json`. The id now comes from the adapter | still needed; the record's id must be read with `agent.current().session_id()` | board.py:707 (`claude_id = agent.current().session_id()`); board_server.py:595–620, 425 |
| D15 waiter on the wrong board | `find_project` and `board_project` unchanged in logic, moved. The registry folder is `RIVER_BOARD_HOME` or the adapter's folder | still needed; the check reads other boards' records through `registry_dir()` (board_server.py:1017–1020), never `~/.claude` directly | board.py:1641–1656, 1657–1669 |
| D11 no-pointer fallback | none | still needed, unchanged | board.py:1657–1669 still exits NO_BOARD |
| D19 skill after a refusal | the skill text is the same | still needed, unchanged | SKILL.md:158–159 (was 157–158) |
| D21 Stop hook outside the board's folder | The hook now takes its session id and folder from `adapter.hook_session` and finds the board with `board.pointer(folder)` of that folder only, then `board.board_folder` | still needed; easier: one seam (`board_folder_of`) to change to the record lookup | board_hooks.py:50–60, 62–77; agent_claude.py:136 |
| D22 Stop hook checks a waiter runs | Hook input now read by the adapter; fixtures exist (`tests/fixtures/claude/stop_hook.json`) | still needed; easier to test with the saved hook input | agent_claude.py:136–222 |
| D10 resume hook | A SessionStart hook now exists (meters, `check_updates`) | still needed; changed: add to the existing SessionStart hook in hooks.json, not a new one | hooks/hooks.json:4; board.py:1478, 1676 |
| D23 server version after restart | `connect` still spawns `HERE/board_server.py` (the caller's version). The update dot now shows "installed X, server runs Y: /reload-plugins in your sessions" | still needed; changed: case R is now visible to the person, not prevented | board.py:200–222 (spawn at 211); board.html:2893–2905 |
| D14 new versions in running conversations | the same dot tells the person to /reload-plugins each session | partly met by Roy for the "tell" half | board.html:2899–2900 |
| D3 moving a card to another session | "Move under" renumbers and keeps `owner` | still needed, unchanged; the name "move" now also means move-under: our UI text should say "move to session" | board_cards.py:58–70 (no owner field) |
| D5 sub-cards | children shown as chips under the parent; spin-offs and move-under give real parent/child cards | superseded in its basic form; what remains is sub-cards across sessions | c07653a; SKILL.md "Card numbers" |
| D9 conversation without the plugin's hook | `owns()` now excludes incoming cards; no change to hooks detection | still needed, unchanged | board.py:375–380 |
| Pointer `.claude/board.json` | format and modes `local`/`joined` unchanged; team data is in `.claude/board/team.json`, a separate file | unchanged | board.py:287–300 |
| Identity: sessions, people, members | New layer above ours: a team member is one board (one `team.json`); `who: "team"` lines carry `by {id, name}`; presence is per board. Incoming cards have no owner session until taken | changed context: W9's "who owns a card" now has three values: a session, nobody (incoming), and after a take the home session. Wave 1 marks and the record must ignore incoming cards | SKILL.md "Team notes"; board.py:375–380 |
| Release rule | CHANGELOG `## Unreleased` per PR, version bumped by the merger | changed: our upstream PRs stop bumping plugin.json | SKILL.md "Releases"; CHANGELOG.md:5–7 |

Cited locations that moved since 0.26.5: `find_project` 1485 → 1641–1656; `board_project` 1501–1511 → 1657–1669;
`wait` 715–746 → 743–782; `connect` 185–196 → 200–222; `open_stream` 555–566 → 595–620; `announce_listening`
599–600 → 642–644; the owner chip's two-session gate 2206 → board.html:2600; the session tab row's gate 3162 →
board.html:3351 and 3628 (with `sessionTabsOn`); SKILL.md 157–158 → 158–159.

## Also relevant: the W16.1 topics (times a session writes)

- **Topic 1, future times (option A in `board.py`).** No new time check: `card_findings` still reports only a
  future `updatedAt` (board.py:985), and `set`/`update`/`batch` still write as given (board.py:1718, 1724). A
  still applies where we said. The new server-written cards (digest, team) use the server's clock
  (`board_team.py:52`, `board_digest.py:372, 430`), so they are not affected. `sidAt` is now stamped from the
  adapter's session id (board.py:268–278); our measurement method still works.
- **Topic 2, unread reads only `updatedAt` (option E in `board.html`).** Unchanged: `facts` 1530–1532, Mark read
  stores the later of now and `updatedAt` (board.html:1920 area), the "New since" list filters `who === "claude"`
  (1925). New: the digest's "Since you last read" uses the same rule (`board_digest.py` `unread_entries`, 174–180),
  so E must change the digest too, or the digest and the page disagree. Open: whether teammates' lines
  (`who: "team"`) should count as news under E; the team link writes `updatedAt` itself with each change
  (board_team.py:52), so today they already mark the card unread.
