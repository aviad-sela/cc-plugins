# Brief build-wave1 — session-aware board, wave 1 (river-board 0.36.0)

Effort: session-aware-board · Stage: build · Agent: fresh builder · Model: opus · Effort: high (code we did not write) ·
Written: 2026-12-21

## What this is

The board finds its board from the shell's folder, and keeps only "name → last conversation id" (`claude_ids.json`).
Wave 1 adds a record per conversation, shows it on the page and in `doctor`, and uses it to stop or redirect a
command whose folder finds a board that is not its conversation's. The design is
`docs/design/session-aware-board/session-aware-board.md` in the W9 worktree
(`~/workspace/git/public/cc-plugins-worktrees/session-aware-board`): read Part 3 "Wave 1", and in Part 4 D1, D15,
D11, D19, D20, D24, D3. All of them are ruled (12-21), as recommended. Section 1.5 lists what 0.35.3 still allows.

## Rules

- Work only in `~/workspace/git/public/cc-plugins-worktrees/river-board-wave1` (branch `feat/river-board-wave1`, cut
  from Roy's `upstream/main` a71c2a5, river-board 0.35.4). Run everything from `plugins/river-board`.
- You may write: `plugins/river-board/skills/board/{board.py, board_server.py, board_doctor.py, board_hooks.py,
  board_cards.py, agent.py, agent_claude.py, agent_codex.py, board.html, SKILL.md}`, `plugins/river-board/tests/*`,
  `plugins/river-board/{CHANGELOG.md, .claude-plugin/plugin.json, docs/reference.md}`,
  `plugins/river-board/codex/skills/river-board/SKILL.md` (only through `python3 codex/make_skill.py`), and
  `docs/agents/codex.md` if a Codex fact needs a source. Nothing else. If another file must change, stop and report.
- No commit, no push. No Codex runs (Codex is not installed; `make_skill.py` only rewrites a text file).
- Scratch boards only: in a `tempfile` folder, with `RIVER_BOARD_HOME` set inside it and a made-up
  `CLAUDE_CODE_SESSION_ID` (for example `11111111-1111-4111-8111-111111111111`). Never run a command against
  `/Users/sela/workspace/git/ops/indigo-platform` (the live board) or with the real registry
  (`~/.claude/river-board`). End every process you start; check with `ps` at the end.
- Only `agent_claude.py` and `agent_codex.py` may name an agent's variables, files or commands
  (`tests/test_agent_guard.py`). The resume command, for example, comes from the adapter.
- Register: plain statements in comments, docstrings, CHANGELOG and skill text, as the existing code writes them.
  Match the existing style; do not reformat code you do not change.
- Tests in this brief are a starting set: keep, change or add, and list what you added.

## Verified facts (a71c2a5, file:line)

| # | Fact | Where |
|---|---|---|
| F1 | Full suite: `python3 -m unittest discover -s tests` from `plugins/river-board`; about 4 min 10 s. Baseline on a71c2a5: see the line under this table | `docs/reference.md:811` |
| F2 | Page tests run the page's own functions under node (`run_node`, `FakeNode`), skipped without node; node v24.10.0 is installed here | `tests/test_board.py:35`, `:154`, `:808` |
| F3 | `BoardTest.setUp` makes a project with `.claude/board.json` `{"mode":"local","title":"Test","session":"home"}` and sets `RIVER_BOARD_HOME` to a temp folder; it does not set `CLAUDE_CODE_SESSION_ID`, so a run inside a Claude Code session inherits the real id | `tests/test_board.py:85-96` |
| F4 | Lookup: `find_project` (nearest `.claude/board.json` up to the home folder's parent) and `board_project(given)` (exits `NO_BOARD` when none) | `board.py:2206`, `:2222`; `NO_BOARD` `:154` |
| F5 | `main` returns early for meters-setup, boards, doctor, init, join; `wait` calls `wait(args.project, …)`; every other command calls `board_project(args.project)` then `board_folder` | `board.py:2235-2262` |
| F6 | `wait()` loops: `board_folder(board_project(given))`, `connect`, `wait_once`; exit 2 process gone, 3 name taken, 4 tab closed, `NO_BOARD` exit 1 | `board.py:900-940` |
| F7 | A joined pointer (`mode: "joined"`) works on the board it names, as the session it names | `board.py:368` (`board_folder`) |
| F8 | The waiter sends `role=waiter&session=<name>&claude_session=<id>` on `/events`; the id is `agent.current().session_id()` | `board.py:857-860`; server `board_server.py:879` |
| F9 | `open_stream` refuses a second waiter under one name (409) and writes `claude_ids[name] = id` to `claude_ids.json` (whole file, under the lock); a second name with the same id is accepted silently | `board_server.py:672-690`; file `:460` |
| F10 | The server keeps the last-heard time per name in memory only (`waiter_heard`, set when a waiter's stream closes); `heard()` adds "now" for connected ones; `/api/ping` returns `sessions`, `heard` | `board_server.py:705`, `:725`, `:880-893` |
| F11 | `listening` event `{sessions, home}` is broadcast to every stream on each connect and leave | `board_server.py:761` |
| F12 | Hooks: SessionStart runs `board_hooks.py start`, Stop runs `stop` (`hooks/hooks.json`). `server_of` gets `(sid, hook folder)` from the adapter (`CLAUDE_PROJECT_DIR`, else the input's `cwd`), the board folder through `board_folder`, and the session name = the pointer's `session` (the folder's session, usually the home name) | `board_hooks.py:68-91`; `agent_claude.py:207-210` |
| F13 | Sightings: `POST /api/seen {sid, event, agent}` (start, prompt, stop without text); a stop with text goes to `POST /api/turn {sid, start, text}` and the server notes stop from it. Neither sends the folder or the name. Unknown body keys are ignored | `board_hooks.py:94-97`, `:205`; `board_server.py:952-959` |
| F14 | `note_hook` keeps `hooks_seen.json` per sid: agent and start/stop/prompt times, newest 50 (`SEEN_KEPT`), added to the board's `.gitignore` on first write | `board_doctor.py:72-90`, `:23` |
| F15 | doctor: `BETWEEN_REPLIES = 5 min`; `waiter_line` says "between replies" within it; `session_report` names sids from `claude_ids` inverted (one name per id) | `board_doctor.py:26`, `:160-176`, `:208-219`; server `:656` |
| F16 | Page rule: a session that owns a card and has no waiter for 60 s is "not listening", 600 s while busy (a running card, or an answered item not closed); counted from when the page saw it leave | `board.html:753-781` |
| F17 | Page doctor view has a "Sessions whose hooks reached the board" table (Session, Agent, Started, Last turn end, Last prompt, Waiter) | `board.html:3165-3185` |
| F18 | Owner chips and tabs: `ownerChip`, session labels, the not-listening mark | `board.html:4036-4050`, `:4010` |
| F19 | Card note box has Send to… and Move under… buttons; Move under keeps `owner` except a team note's card | `board.html:2147-2215`; `board_cards.py:104` |
| F20 | A waiter wakes for an item on a card it owns with `status: "answered"` and no `seenAt` (or `repliedAt` later); `owns` = `(owner or home) == session`, never an `incoming` card | `board.py:447-461`, `:686` |
| F21 | Registry: `registry_dir()` = `$RIVER_BOARD_HOME/boards` else the adapter's folder; one `<sha16>.json` per board `{project, title, session, startedAt}`, written when its server starts; `list_boards` drops entries whose folder has no local pointer | `board_server.py:1168-1195`; `board.py:399` |
| F22 | Skill: "If it ends with any other error, say so once in the chat and start it again" | `skills/board/SKILL.md:166-167` |
| F23 | Codex adapter `session_id()` reads `CODEX_SESSION_ID` / `CODEX_THREAD_ID`; Codex runs no waiter (`REPLIES_THROUGH_HOOKS`) | `agent_codex.py:33-35` |
| F24 | Releases: our PRs #5, #7, #9 bumped plugin.json and wrote `## <version> (<date>)`. The operator ruled the same for this PR (12-21), although `SKILL.md` "Releases" says a PR writes `## Unreleased`; leave that skill text alone. `tests/test_updates.py:337` checks the heading | `git show b1279f4 --stat` |

Baseline on a71c2a5 (run 2026-12-21 from a Claude Code session): `Ran 698 tests in 244.778s` / `OK (skipped=1)`,
exit 0. Log: `/private/tmp/claude-501/-Users-sela-workspace-git-ops-indigo-platform/46404af5-193e-4b45-930d-47a14a8647d6/scratchpad/wave1_baseline.log`.

## Decisions already made (12-21)

- D1 A: a record per conversation id beside `claude_ids.json` (which stays, as written today), with an info click
  and a one-line hover. Sub-question B: one "not listening" rule, the page's 1 min / 10 min busy, for page and doctor.
- D15 B, scope A: every command (not only `wait`) ends with exit 5 when its conversation is recorded on at least one
  board and not on the board the folder found. Only when no `--project` is given and the command has a conversation
  id. The waiter's first line (Roy's step) is kept as information.
- D11 B: no pointer → the one board the conversation is recorded on, with one printed line; several → exit with the
  list and ask for `--project`; none → `NO_BOARD` as today.
- D19 A: the skill does not retry exit 1 "No board here" or exit 5.
- D20 A: the reproduced incident is 12-16 13:32, two names on one conversation.
- D24 B + D3 A: `board.py sessions`, a Sessions view on the page (home session first), and "Move to session" on any
  card, which writes an answered item of kind `moved` so the new owner's waiter wakes.
- Version 0.36.0, CHANGELOG `## 0.36.0 (2026-12-21)` (or the day you finish).

## Steps

Write each step's tests first and run them on the unchanged code to see them fail; keep that output for the report.

1. **The record (D1).** New file `.claude/board/sessions.json` beside `claude_ids.json`, written whole under the
   store's lock, added to the board's `.gitignore` like `hooks_seen.json`, newest 50 kept. Proposed shape (refine
   if the code asks; say so):
   `{"<id>": {"agent", "folder", "folderSession", "start", "prompt", "stop",
   "names": {"<name>": {"since", "heard", "folder", "previous", "changedAt"}}}}`.
   - The hooks add `folder` (the hook folder) and `session` (the folder's session name) to `/api/seen` and
     `/api/turn`. `folderSession` comes from the hooks; `names` only from waiters.
   - The waiter adds `&folder=<its cwd>` to `/events`. On connect: `names[name].since` (kept across reconnects of
     the same id under the same name), `heard` = now, `folder`; when another id held that name, `previous` and
     `changedAt`. On leave: `heard` = now.
   - Ids are checked against `^[A-Za-z0-9-]{1,100}$` before they are stored (they are shown in a command to copy).
   - `claude_ids.json` and `hooks_seen.json` are still written as today, so an older server and an older doctor keep
     working.
   - Check: a server test connects two waiters with one id as `alpha` and `beta`; `sessions.json` holds that id with
     both names, and a hook sighting with folder and session lands in the same entry.
2. **The record on the page and in doctor (D1).**
   - The `listening` event carries `records` (the record, with `resume` per id from the adapter), so every page
     gets it on each connect and leave. `/api/ping` may carry it too.
   - Page: the header chip (home session), each owner chip and tab. Hover, one line: "d159aa24 · Claude Code ·
     listening since 13:32 · started in indigo-platform"; for Codex, "hooks seen 14:02". An info click opens the
     detail with the resume command and a copy button.
   - Two marks show without hovering, styled like "not listening": "two names" (one id holds two names whose
     waiters were heard within 10 min of each other) and "changed" (the id behind a name changed less than 10 min
     after the previous id was heard).
   - One rule: `doctor` reads `heard` from the record and the page's 60 s / 600 s-busy rule. "Busy" needs the
     board's cards, so the server computes it from its own data. Remove `BETWEEN_REPLIES`; `waiter_line` and
     `session_report` use the shared rule. `session_report` names every id from the record, Codex included.
   - Check: node page tests for the hover text and both marks; doctor tests for the 60 s / 600 s cases.
3. **The waiter's first line (Roy).** Once per waiter process, after the first connect, print and flush one line:
   `Listening on <title> (<folder>) as <name>, since <HH:MM>` or `…, first time on this board`. It goes before any
   wake output. Check: a test reads the line from a waiter subprocess while it still runs.
4. **The incident test (D20) and mixed versions.**
   - The 12-16 13:32 case end to end: two waiters, one id, two names → the record names both, and the page marks
     both (node).
   - An old board.py against the new server: use a copy of the a71c2a5 skill, like `skill_copy` at
     `test_board.py:120`; `git show a71c2a5:<path>` gives the files. The record has no waiter folder, and nothing
     fails.
   - The new board.py against an old server: it waits as before; D15 and D11 still work from `claude_ids.json`.
5. **The check (D15 B, every command).**
   - One function, for example `recorded_boards(conversation_id)`: read the registry (F21); for each entry whose
     folder still has a local pointer, read `sessions.json` and `claude_ids.json` from disk. Return the board
     folders where the id is a key of the record or a value of `claude_ids`. Start no server and make no request.
   - In `board_project` (or a wrapper that `main` and `wait` both call), after resolving `board_folder`: when
     `given` is None and the id is non-empty, the found board is not among the recorded ones, and the list is not
     empty → `sys.exit` with code 5 and the message from D15 B (both boards, both `--project` commands; for a
     non-wait command, its own form).
   - Hooks keep using `board_folder` and never exit.
   - Check: the W case (Outer/Inner, as in `case_run_0353.py`) with `wait` and with `batch` → exit 5, nothing
     written to Inner, no server started there. With `--project` it runs.
6. **No pointer (D11 B).** In the same place, when `find_project` finds nothing:
   - Exactly one recorded board: use it and print "No board here or above: using <title> (<folder>), where this
     conversation is <name>" on stderr. stdout carries JSON for get, list and batch, so the line must not go there.
   - Several: exit 1 with the list and the `--project` form.
   - None: `NO_BOARD`.
   - Check: the 12-17 case. A waiter connects from the board's folder, then `get meta board` and `wait` run from a
     sibling folder with no pointer: both reach the board, and the line appears on stderr.
7. **Skill (D19, and the new behaviour).** In "Wake-up", next to `SKILL.md:166`, add:
   - exit 1 "No board here" and exit 5 are not retried: run the printed command or `cd` to the board's folder, and
     say so in the chat;
   - what the first line means;
   - the D11 stderr line;
   - a `moved` item: the card is now yours, stamp it and close it;
   - `board.py sessions`.
   Then run `python3 codex/make_skill.py`. Check: `tests/test_agent_codex.py` passes.
8. **Sessions and Move to session (D24 B, D3 A).**
   - `board.py sessions`: one line per name, the home session first (marked as the one that reads the phone page),
     with the folder, the last conversation id, the agent, last heard, and the adapter's resume command.
   - Page: a Sessions view with the same rows and a copy button (see Q4).
   - "Move to session…" in every card's note box, beside Move under…: pick a session from the record's names and the
     owners on the board. It writes `owner`, plus an item `kind: "moved"`, `askedBy: "you"`, `status: "answered"`,
     `repliedAt` now, and the title "Moved to <new> from <old>", so the new owner's waiter wakes (F20).
   - Check: a CLI test of `sessions`; a node test that Move to session writes both docs; a waiter test that the new
     owner wakes for it.
9. **Release.** plugin.json 0.36.0; CHANGELOG `## 0.36.0 (<date>)` with one to four plain lines a person will
   notice; `docs/reference.md` gets the new command, file and exit code.

## Gate (all must hold before the report)

- The full suite: exit 0, and the number of tests run ≥ the baseline plus the ones you added; quote the summary line.
  Run the suite with `CLAUDE_CODE_SESSION_ID` unset, and once with a made-up one set, so that a real session id
  cannot change the results (see Q5).
- One assertion falsified and restored: change one asserted value in a new test, show the failing run, restore it,
  and show it passing.
- A scratch-board run with `case_run_0353.py`'s method (in
  `/private/tmp/claude-501/-Users-sela-workspace-git-ops-indigo-platform/46404af5-193e-4b45-930d-47a14a8647d6/scratchpad/`;
  copy it, do not edit it), on this branch's code:
  - S from a sibling folder after one connect → reaches the board;
  - W → exit 5, Inner untouched;
  - two names → both recorded, and the page data marks both.
  End every process and remove the folder.
- `ps` shows no process you started; `git status` lists only the files above.

## Open questions (the code forces a choice; recommended option first)

- Q1. A conversation whose only record on a board is a hook sighting (no waiter yet): does it count as "recorded" for
  D15/D11? **A: yes** (the hook ran with that board's folder as the project, so it is the conversation's board, and
  D15 then works from the first command). B: waiter records only.
- Q2. Which entries count for "changed" and "two names": **A: within 10 min** (the page's busy window). B: any time
  since the server started.
- Q3. Codex resume command: **A: none shown** ("resume it from Codex's session list"), because the design marks
  `codex resume <id>` as not checked. B: show `codex resume <id>` with a source in `docs/agents/codex.md`.
- Q4. Sessions view: **A: rework the doctor view's sessions table** (F17) into "Sessions", home first, with the resume
  copy button. B: a new header panel.
- Q5. Tests and the real session id: **A: `BoardTest.setUp` pins `CLAUDE_CODE_SESSION_ID` to ""** (and the D15/D11
  tests set their own), so a suite run from inside a conversation is not refused by the new check. B: leave the
  environment alone.
- Q6. `doctor` run from a folder whose board is not the conversation's: **A: add an info line** naming the recorded
  board (the same function, a few lines). B: leave doctor's lookup as it is.

Answer these in the report with what you chose and why; if a choice changes a ruling, stop and report.

## Report (fill in, at most 60 lines)

- Builder agent id: not visible to the builder (the caller has it). No commit, no push.
- Files touched (under `plugins/river-board/`, +/−): skills/board: board.html +191/−, board.py +181/−, board_doctor.py
  +167/−, board_server.py +116/−, board_cards.py +26, board_hooks.py +27/−, agent_claude.py +8, agent_codex.py +6,
  SKILL.md +19; codex/skills/river-board/SKILL.md (make_skill.py); CHANGELOG.md +12; plugin.json 0.36.0;
  docs/reference.md +40; tests: test_sessions.py new (565 lines), test_board.py, test_doctor.py, test_digest.py,
  test_phone.py, test_team.py. Total 18 files changed, +776/−111, plus test_sessions.py.
- Per step: all done. Deviations: (1) /api/turn carries no folder/session: `keep_turn` refuses any body other than
  `{sid,start,text}` (F13 is wrong there), so an older server would drop the turn; folder/session come from /api/seen
  (start, prompt, stop without text), and every turn starts with a prompt sighting. (2) The record entry also keeps
  `agent` when only a waiter wrote it (the server's adapter). (3) First line prints `since MM-DD HH:MM UTC` (the design
  note's "12-16 13:32" form), not bare HH:MM. Against an old server it always says "first time" (no record). (4) Step 2:
  "changed" also expires 10 min after the change, else a normal handover keeps the mark forever. Owner chips get hover
  and marks but no i (a button inside the card head); the i is on the header and on each tab. (5) Step 8: the Sessions
  rows are one per (name, conversation): the latest per name first, older ones marked "earlier"; `board.py sessions`
  prints the latest per name only. New routes: GET /api/sessions, POST /api/move-session (`board_cards.move_session_writes`).
  (6) The waiter's first line goes on stdout, so 14 existing waiter tests that read line 0 now skip it (`wake_lines`).
- Q1–Q6: all A, except Q1 = B (the coordinator's change in fix round 1): only a waiter's names (sessions.json `names`,
  claude_ids.json) make a conversation recorded on a board, for D15 and D11; hook sightings stay for the page and
  doctor (test `test_a_hook_sighting_alone_does_not_refuse`). Q2 10 min (BUSY_AWAY_MS). Q3 no
  Codex command: codex.md documents only `codex exec resume`. Q4 the doctor dialog's table became "Sessions". Q5
  `BoardTest.setUp` pins `CLAUDE_CODE_SESSION_ID=""`. Q6 doctor adds an `info` line "conversation's board".
- Tests added (test_sessions.py, 23): SessionRecordTest (two names recorded; name changes; hooks send folder+session;
  non-plain id not recorded; newest 50 kept; listening event carries record+resume; ping `busy`), DoctorRuleTest
  (60 s / 600 s; session_report names every conversation, home first), WaiterFirstLineTest, SessionPageTest (hover and
  marks; 12-16 incident end to end), MixedVersionTest (old waiter/new server; new waiter/old server incl. D15/D11 from
  claude_ids), BoardCheckTest (recorded_boards; W exit 5 for wait and batch; hook sighting enough; 12-17 no pointer;
  several/none; doctor info), SessionsAndMoveTest (sessions CLI; Move to session writes both docs; new owner wakes).
  Changed: test_doctor between-replies test (3 min → the 60 s / 600 s rule), .gitignore expectation (+sessions.json).
  All 23 failed on the unchanged code (log: scratchpad `wave1_tests_before.log`; the hooks test via the a71c2a5 file).
- Gate: before `Ran 698 tests in 244.778s` / `OK (skipped=1)`. After, id unset: `Ran 721 tests in 250.596s` /
  `OK (skipped=1)`, exit 0; id 33333333-… set: `Ran 721 tests in 250.737s` / `OK (skipped=1)`, exit 0. Falsified:
  `test_the_w_case_ends_with_exit_5_and_writes_nothing`, 5 → 6: `AssertionError: 5 != 6 : This conversation is alpha on
  Test (…), and Inner (…/sub), the board found from this folder, has no record of it.`; restored: OK (the first restored
  run reused a stale .pyc from a same-second edit; cleared). Scratch run (`case_run_wave1.py`, a copy): two names → both
  listen, sessions.json names alpha+beta, page marks `[['two names'], ['two names']]`; S from sibling → reached Outer,
  stderr "No board here or above: using Outer (…/proj), where this conversation is alpha and beta", no .claude made;
  W → exit 5, stdout empty, Inner has no .claude/board and no server, registry holds only Outer. Cleanup: no server
  alive, folder removed. `ps`: no process of mine left. `git status`: only the files above.
- Mixed-version results: a71c2a5 board.py against the new server: record has names without folder, waiter runs,
  /api/sessions 200. New board.py against an a71c2a5 server: waits, first line printed, no sessions.json; D15 (exit 5)
  and D11 (reached the board) work from claude_ids.json.
- What is not verified: the page in a real browser (layout of the marks, the i, the dialog, Move to session form; only
  node tests of the functions); a real Claude Code session's hooks writing folder/session (tested by running
  board_hooks.py with a recorded-shape input); Codex end to end; that `claude --resume <id>` from the recorded folder
  reopens the conversation. No independent review has been run.
