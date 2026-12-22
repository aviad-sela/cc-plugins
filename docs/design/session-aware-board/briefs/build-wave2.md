# Brief build-wave2 — session-aware board, wave 2 (river-board 0.41.0)

Effort: session-aware-board · Stage: build · Agent: fresh builder · Model: opus · Effort: high (code we did not write) ·
Written: 2026-12-21; updated 2026-12-22 (rulings, base 0.40.1)

## What this is

Wave 1 (0.38.0, merged 12-21 as PR 10) added the session record (`sessions.json`), the check in every command (exit 5), the no-pointer
fallback and the Sessions view. Wave 2 uses the record from the hooks and closes three gaps wave 1 leaves:

- turns from a conversation started outside the board's folder never reach the board (2a);
- a conversation whose waiter ended keeps working without listening (2b);
- a resumed conversation is deaf until the person types (2c).

It also keeps a restarted server on the installed version (2d), and shows a missing hook on the page (2g).

The design is `docs/design/session-aware-board/session-aware-board.md` in the W9 worktree
(`~/workspace/git/public/cc-plugins-worktrees/session-aware-board`). Read Part 3 "Wave 2: right after wave 1, except
2e and 2f", and in Part 4: D21, D22, D10, D23 and D9. All are ruled (12-21). Out of scope: 2e (`closedAt`) and 2f (move
cards when closing a tab), which each wait for an incident.

## Rules

- Work only in `~/workspace/git/public/cc-plugins-worktrees/river-board-wave2`, on branch `feat/river-board-wave2`,
  cut 12-22 from Roy's main at 821bb33 (0.40.1), which contains wave 1. Run everything from `plugins/river-board`.
  Line numbers below are from the wave 1 tree. Roy's 0.38.1 to 0.40.1 changed `board_hooks.py` (21 lines),
  `board_server.py`, `board_doctor.py` and `board.html` since then: check each line before you rely on it.
- You may write:
  - `plugins/river-board/hooks/hooks.json`;
  - in `plugins/river-board/skills/board/`: `board_hooks.py`, `board.py`, `board_server.py`, `board_doctor.py`,
    `agent_claude.py`, `agent_codex.py` and `agent_bob.py` (the last two only when an adapter function must exist in
    every adapter: Codex and Bob get the no-op), `board.html` and `SKILL.md`;
  - `plugins/river-board/tests/*`, including new fixtures under `tests/fixtures/claude/`;
  - `plugins/river-board/{CHANGELOG.md, .claude-plugin/plugin.json, docs/reference.md}`;
  - `plugins/river-board/codex/skills/river-board/SKILL.md`, only through `python3 codex/make_skill.py`;
  - `plugins/river-board/bob/skills/board/SKILL.md`, only through `python3 bob/make_skill.py`. If the Bob maker refuses
    a changed SKILL.md line, adjust only its expected text in `bob/make_skill.py`, keeping the Bob copy's meaning.
    No Bob runs and no Bob tests beyond the existing unit suite.

  Nothing else. If another file must change, stop and report.
- No commit, no push, no Codex runs.
- Scratch boards only: a `tempfile` folder with `RIVER_BOARD_HOME` set inside it and a made-up
  `CLAUDE_CODE_SESSION_ID`. Never run a command against `/Users/sela/workspace/git/ops/indigo-platform` (the live
  board) or with the real registry (`~/.claude/river-board`). End every process you start, and check with `ps`.
- The scratch tests that run Claude Code (T-2b, T-2c below) run only as this brief says (see Q1). Never with the
  river-board plugin pointed at a live board.
- Only the adapters (`agent_claude.py`, `agent_codex.py`) may name an agent's variables, files, hook formats or
  commands (`tests/test_agent_guard.py`). The Stop hook's block output and the SessionStart context line are
  Claude Code formats: write them as adapter functions.
- Hooks never fail the session: every new path stays inside `run()`'s `try` (`board_hooks.py:216`), and the process
  always exits 0 (`main`, `:226`).
- Register: plain statements in comments, docstrings, CHANGELOG and skill text, in the existing style.
- The tests below are a starting set: keep, change or add them, and list what you added.

## Verified facts (wave 1 tree, file:line)

| # | Fact | Where |
|---|---|---|
| F1 | Claude Code's hooks: SessionStart runs `board.py meters-setup --hook`, then `board_hooks.py start --agent claude`; Stop runs `board_hooks.py stop --agent claude`. No matchers, timeout 10 s, every command ends `\|\| true`. No UserPromptSubmit entry for Claude Code | `hooks/hooks.json` |
| F2 | `main` reads the input as JSON from stdin, runs the event in a thread for at most `HOOK_SECONDS = 5`, prints what the event returned (`said[0]`) on stdout, and always ends with `os._exit(0)` | `board_hooks.py:40`, `:226-252` |
| F3 | `board_folder_of(folder)`: the board of the hook's folder, or the board its pointer joined; None otherwise. It looks only at the start folder, on purpose (D21) | `board_hooks.py:70-79` |
| F4 | `server_of(hook)` → `(adapter, sid, server, folder, session, hook_folder)`. `sid` and `hook_folder` come from `adapter.hook_session` (`CLAUDE_PROJECT_DIR`, else the input's `cwd`); `session` is the folder's session (`board_folder(...)[1]`) | `board_hooks.py:82-93`; `agent_claude.py:222-225` |
| F5 | `seen()` posts `/api/seen {sid, event, agent, folder, session}` (wave 1) | `board_hooks.py:96-100` |
| F6 | `stop(hook)`: with text it posts `/api/turn {sid, start, text}` (exactly those keys: an older server refuses others); without text, `seen(... "stop" ...)`. It returns output only on an adapter whose replies come through the hooks, and never when `stop_hook_active` is true | `board_hooks.py:198-213`, `:211` |
| F7 | `start(hook)`: posts the start sighting. On Claude Code it returns "" (`REPLIES_THROUGH_HOOKS = False`); on Codex it returns the board's status and the waiting replies through `adapter.hook_output` | `board_hooks.py:169-187`; `agent_claude.py:26`, `:215-218` |
| F8 | The server keeps a turn only when the session wrote a transcript line through `board.py` in that turn (`keep_turn`), matched by `sid` | `board_hooks.py:6-9`; `board_server.py` `keep_turn` |
| F9 | `recorded_boards(conversation_id)`: the registered boards on which this conversation's waiter listened (Q1 B: names from waiters only; a hook sighting is not enough), read from disk, with no request. `recorded_names(folder, id)` gives the names | `board.py:2284-2316` |
| F10 | `connect(project)` starts `board_server.py` from `HERE` (its own code folder) when no server answers. It replaces a running server older than its own version (`older_than_plugin`, compared with `plugin_version`, which `board.py` imports from `board_server`). The waiter calls `connect` on every pass | `board.py:261-281`, `:210-219`, `:137`; `wait` `:920` |
| F11 | `installed_version(project)` / `highest_install(project)`: the highest river-board install that reaches this project, from the adapter's `installs()`. The entry may have `installPath` | `board_server.py:406-420`, `:429`; `agent_claude.py:96-109` |
| F12 | This machine: `installed_plugins.json` has `river-board@cc-plugins`, user scope, version 0.35.3, `installPath` `~/.claude/plugins/cache/cc-plugins/river-board/0.35.3` (present, with `skills/board/board_server.py`). The marketplace is a local folder (the clone) | read 12-21 |
| F13 | Tests give a fake home with an `installed_plugins.json` through `fake_home(installed=...)` | `tests/test_board.py:343-350` |
| F14 | Hook tests run `board_hooks.py` as a subprocess with `CLAUDE_PROJECT_DIR` and a JSON input (`run_hook`, `stop_input`). The saved Stop input `tests/fixtures/claude/stop_hook.json` has `cwd, hook_event_name, last_assistant_message, permission_mode, session_id, stop_hook_active, transcript_path`, and no `background_tasks`. `session_start.json` has `source: "startup"` | `tests/test_turns.py:141-151`; fixtures |
| F15 | A closed tab: `end_waiter` sends `tabclosed`, or marks the session for `END_MARK_SECONDS = 600` in memory only; the page's close also archives the session's cards | `board_server.py:65-67`, `:766-779` |
| F16 | doctor's hook check: `seen_line` reports "not seen for this session (<sid>)" with `hook_fix` ("A session that was already running when the plugin was installed or updated needs /reload-plugins"). Any sighting counts as a start for a session older than the server | `board_doctor.py:220-261` |
| F17 | The page: `hooksSeen(record)` gives the newest hook time; `sessionRecord(name)` gives the record behind a name; `sessionMarks(name)` gives the marks "two names" and "changed", drawn by `markSpans`; the detail shows "Hooks seen" | `board.html:806`, `:810`, `:840-855`, `:3284` |
| F18 | Releases: plugin.json is 0.40.1 and the CHANGELOG's newest heading is `## 0.40.1 (2026-12-22)`. `tests/test_updates.py` checks the heading | `.claude-plugin/plugin.json:3`; `CHANGELOG.md:9` |
| F19 | The skill: "Wake-up" starts at `SKILL.md:138`; the waiter is `python3 <skill folder>/board.py wait --session <name>`, run in the background | `SKILL.md:138-145` |

From Claude Code's hook documentation (code.claude.com/docs/en/hooks, read 12-21; not tried here):

| # | Documented | Used by |
|---|---|---|
| H1 | Stop input has `stop_hook_active`, `last_assistant_message`, `background_tasks` and `session_crons`. Each task has `id`, `type` (`shell`, `subagent`, `monitor`, …), `status`, `description`, and `command` (shell and monitor tasks, capped at 1000 characters). "Both arrays are present when the task registry is reachable and are empty when nothing is in flight" | 2b |
| H2 | A Stop hook keeps Claude working with `{"decision": "block", "reason": "..."}` on stdout and exit 0. Exit 2 does the same, with stderr as the reason. `stop_hook_active` is true "when Claude Code is already continuing as a result of a stop hook". After 8 consecutive continuations Claude Code overrides the next block; the count resets when Claude calls a tool | 2b |
| H3 | SessionStart `source` is `startup`, `resume` (`--resume`, `--continue`, `/resume`), `clear`, `compact` or `fork`, and the same values work as matchers. Plain-text stdout, or `hookSpecificOutput.additionalContext`, is added to Claude's context; SessionStart cannot block | 2c |
| H4 | `asyncRewake: true` on a command hook: "runs in the background and wakes Claude on exit code 2"; stderr (or stdout) is shown to Claude as a system reminder; `timeout` is still enforced. Quoted 12-17 (review/design-review-1.md R14), not re-read 12-21: "An `asyncRewake` hook that exits with code 2 wakes an idle session immediately" | 2c, only after T-2c |

## Decisions already made (12-21; Q1-Q6 and 2d ruled 12-22: all as recommended)

- 2a, D21 A: with no board in its start folder, the Stop hook (and start) finds the board through the record: the one
  board on which this conversation's waiter listened. Before D9's mark.
- 2b, D22 A, after T-2b: at a turn end on Claude Code, when the conversation is on the board as a waiter and no
  `board.py … wait` is among its background tasks, the Stop hook blocks once with the command to start one.
- 2c, D10 A, after T-2c: on `resume` and `compact`, the start hook gives a Claude Code conversation that is on the
  board its board line. A fresh start (`startup`, `clear`, `fork`) gets nothing.
- 2d, D23 A: whoever starts the server, the waiter included, starts the newer of its own `board_server.py` and the
  installed one.
- 2g, D9 "detect it": the page shows a missing hook per session, as a mark beside "two names" and "changed". Last.
- Version 0.41.0, CHANGELOG `## 0.41.0 (<date>)`.
- Q1 A, Q2 A, Q3 A, Q4 A, Q5 A, Q6 A (12-22): see Open questions, each now ruled.

## Steps

Write each step's tests first and show them fail on the unchanged code; keep that output for the report.

1. **2d: the installed version's server (D23).** In `connect`, when it must start a server, start
   `<installPath>/skills/board/board_server.py` when the highest install reaching this project
   (`board_server.highest_install`) is newer than this code's `plugin_version()` and that file exists. Otherwise start
   `HERE / "board_server.py"`, as today. Starting the newer of the two avoids a loop in a development clone that is
   newer than the install: there `older_than_plugin` would otherwise stop the installed server again on every
   command. The "Restarted the board server" line names the version that started. Check:
   - a test with `fake_home(installed=...)` and a copy of the skill labelled with a higher version: an ended server
     comes back on the installed copy's version;
   - with the install older than this code, it comes back on this code's version;
   - with no install, it comes back as today.
2. **2a: the Stop hook outside the board's folder (D21).** In `server_of` (or `board_folder_of`, as D21 says), when
   the hook's folder has no board, use `board.recorded_boards(sid)`:
   - exactly one board: use it;
   - none or several: nothing, as today.

   The `session` sent in `seen()` stays the folder's session: none, for a folder with no board. The record must not
   learn a folder session the folder does not have. A folder that has a board keeps it, even when the conversation is
   recorded elsewhere (see Q4). Check:
   - a conversation whose waiter listened on board B posts a turn from a sibling folder with no pointer: the turn is
     kept on B, when the session wrote a line in that turn;
   - a conversation not recorded anywhere, from the same folder: nothing is posted;
   - a conversation recorded on two boards: nothing is posted.
3. **T-2b, then 2b: the Stop hook checks a waiter runs (D22).** Run T-2b (below) first. Save the captured Stop input
   as `tests/fixtures/claude/stop_hook_background.json`, after replacing the session id and paths with placeholders.
   If T-2b shows `background_tasks` missing, or a shell task without its `command`, stop and report: the step's design
   rests on it. Then build. At a Stop on an adapter with a waiter (not `REPLIES_THROUGH_HOOKS`), block when all of
   these hold:
   - `stop_hook_active` is not true;
   - `background_tasks` is present (a missing field means "unknown": do nothing);
   - no task of `type` `shell` (or `monitor`) has a `command` matching `board\.py["']?\s+(?:--project\s+\S+\s+)?wait\b`;
   - the board was found (folder or record) and this `sid` is recorded there as the waiter of name N
     (`recorded_names`);
   - N is not listening now under another conversation (`/api/ping` `sessions`, plus the record's `names[N]`; if
     another id holds N, a new conversation took the name: do nothing);
   - N owns at least one card that is neither done nor archived, or N is the home session (see Q3; a closed tab
     archived its cards, F15).

   The block output comes from a new adapter function (for example `agent_claude.stop_block(reason)` returning the
   JSON line; Codex returns ""). The reason, one or two sentences: "river-board: your waiter for session N on <title>
   is not running, so replies on its cards wait unread. Start it in the background: python3 <BOARD_SCRIPT> wait
   --session N" (with `--project <folder>` when the board was found through the record). Check:
   - unit tests on the saved fixture, with and without a matching task, with `stop_hook_active` true, with the field
     missing, with N held by another id, and with N owning no open card;
   - one end-to-end hook run against a scratch server.
4. **T-2c, then 2c: the board line at resume and compaction (D10).** Build the context line now; it rests on H3,
   which is documented and needs no wake. In `start(hook)` on Claude Code:
   - when `source` is `resume` or `compact` and the conversation is recorded as a waiter on the board found (folder
     or record), return the board line through a new adapter function: the board's title and folder, the session
     name, the exact waiter command, and "exit 1 'No board here' and exit 5 are not retried, see the skill's
     Wake-up". Plain text on stdout is enough (H3);
   - otherwise "".

   The wake (an extra SessionStart entry with `"matcher": "resume"` and `"asyncRewake": true`, which exits 2 when the
   conversation is recorded on the board): prepare it, but add it to `hooks.json` only when T-2c's result says an idle
   resumed conversation woke (Q2). Check:
   - tests with `session_start.json` set to `source` resume, compact and startup;
   - recorded and not recorded.
5. **2g: the missing-hook mark (D9).** The record already holds the hook times (`start`, `prompt`, `stop`) and the
   waiter's names. Add a third mark to `sessionMarks(name)`, "no hooks", for a Claude Code conversation whose waiter
   holds N, when none of the conversation's hook times is set and its waiter's `since` is more than 10 minutes old
   (see Q5). The tip uses doctor's fix text ("type /reload-plugins in that conversation"). Doctor's `session_report`
   rows get the same flag, so the CLI and the page agree. Codex conversations, which run no waiter, are not marked.
   Check:
   - node tests: marked, not marked once any hook time is set, not marked within 10 minutes, not marked for Codex;
   - a doctor test.
6. **Skill.** In "Wake-up", add:
   - what the Stop hook's block means: start the waiter as printed, then end the turn;
   - what the board line at a resume or compaction means;
   - the "no hooks" mark.

   Then run `python3 codex/make_skill.py`.
7. **Release.** plugin.json 0.41.0; CHANGELOG `## 0.41.0 (<date>)`, one to four plain lines a person will notice;
   `docs/reference.md`: the hooks section (what each hook now does), the server start rule, the new mark.

## The scratch tests

**T-2b, the Stop input with a background task, and the loop guard.** It needs Claude Code; see Q1 for who runs it.

- **What is installed, and where:** a scratch folder, for example `<scratchpad>/wave2-t2b/`, with no `.claude/board.json`
  in it or above it, inside the scratchpad, so river-board's hooks find no board there. In it,
  `.claude/settings.json`:
  `{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "python3 <abs>/log_stop.py"}]}]}}`.
  `log_stop.py` appends its stdin as one JSON line to `stop_inputs.jsonl`. On its first call only, when
  `stop_hook_active` is false and no shell task's `command` contains `sleep 120`, it prints
  `{"decision": "block", "reason": "Start the shell command sleep 120 in the background, then end your turn."}`.
- **What the session does:**
  - headless: `cd <scratch> && claude -p "Reply with the word ready." --model haiku --setting-sources project,local --allowedTools "Bash(sleep:*)"`.
    `--setting-sources project,local` keeps the person's user settings, and so the installed river-board plugin
    pointed at the live board, out of the run; the scratch folder's own Stop hook still runs;
  - interactive: the operator opens a Claude Code tab in the scratch folder, sends "Reply with the word ready.", and
    lets it run.
- **What proves the behaviour:**
  - `stop_inputs.jsonl` has exactly two lines. The first has `stop_hook_active` false. The second has
    `stop_hook_active` true and a `background_tasks` entry with `type` `shell` and `command` `sleep 120`;
  - no third line: the loop ended;
  - the run ended on its own.

  Record whether headless and interactive agree.

**T-2c, the source at resume and the wake.** Interactive only: it needs a resume. The operator runs it, in about 5
minutes.

- **What is installed:** a scratch folder `<scratchpad>/wave2-t2c/` with `.claude/settings.json` holding two
  SessionStart entries:
  - (a) no matcher: `log_start.py` appends `{source, session_id, at}` to `start_inputs.jsonl` and prints
    `SCRATCH: session start, source <source>`;
  - (b) `"matcher": "resume"`, `"asyncRewake": true`, `"timeout": 30`: `sleep 5; echo "SCRATCH-REWAKE: reply with the
    word WOKE" >&2; exit 2`.
- **What the operator does:**
  1. Open a Claude Code tab in VS Code on the folder, send "hi", note the session id (`/status`).
  2. Close VS Code completely, reopen it, and let the tab be restored. Type nothing, and wait 30 s.
  3. Repeat in a terminal: `claude --resume <id>`, type nothing, wait 30 s.
  4. Type `/compact` in the conversation.
- **What proves the behaviour:**
  - `start_inputs.jsonl` shows `resume` and then `compact` with the same `session_id`;
  - whether the restored VS Code tab started its process at VS Code's start or only when the tab was opened (the
    `at` times);
  - whether the conversation replied "WOKE" on its own after the resume, in VS Code and in the terminal.

  Wake seen → step 4's asyncRewake entry goes in. Not seen → the context line only, and the result is written into
  D10 in the design note.

## Gate (all must hold before the report)

- The full suite: `python3 -m unittest discover -s tests` from `plugins/river-board`. First run it on the unchanged
  tree and quote its summary line as the baseline. At the end: exit 0, and the number run must be at least the
  baseline plus your new tests.
  Run it once with `CLAUDE_CODE_SESSION_ID` unset and once with a made-up one. Quote both summary lines.
- One assertion falsified and restored: show the failing run, then the passing one.
- A scratch-board run of the new paths:
  - a Stop hook from a sibling folder posts its turn to the recorded board;
  - a Stop input with no waiter task gives the block line, and with `stop_hook_active` true gives nothing;
  - an ended server comes back on the installed copy's version with a fake home.

  End every process, and remove the folder.
- T-2b's result, and T-2c's if the operator has run it, are in the report.
- `ps` shows no process you started, and `git status` lists only the files above.

## Open questions (ruled 12-22: A on each; kept for the reasons)

- Q1. Who runs T-2b?
  - **A: you, headless (`claude -p`, model haiku, two short runs in the scratch folder), and the operator repeats it
    interactively before the PR.** It costs a few cents and unblocks step 3.
  - B: the operator runs it before you start step 3.
- Q2. The wake at resume:
  - **A: build the context line now; add the asyncRewake entry only after T-2c shows an idle resumed conversation
    woke.**
  - B: add both now.
- Q3. Which conversations 2b blocks:
  - **A: only when the session owns an open card or is the home session.** A closed tab archived its cards, so a
    closed session is not pushed back.
  - B: any conversation recorded as a waiter.
- Q4. A hook in a folder whose board does not record the conversation, while another board does:
  - **A: keep the folder's board, as today.** Hooks never redirect; D15 handles the commands.
  - B: post to the recorded board.
- Q5. When "no hooks" shows:
  - **A: the waiter's `since` is older than 10 minutes and no hook time is set.** A first turn longer than 10 minutes
    can show it early.
  - B: only once the server has seen this conversation's waiter reconnect, which shows a turn ended.
- Q6. A waiter task started through a wrapper (`cd … && python3 …/board.py wait …`, or a `--project` form):
  - **A: match `board.py` followed by `wait` anywhere in the command.**
  - B: require `board.py wait --session N` exactly.

Each is ruled A. If the code makes a ruling wrong, stop and report.

## Report (fill in, at most 60 lines)

- Builder agent id:
- Branch base SHA (wave 1) and files touched (path, +/− lines):
- Per step: done / deviated (what and why):
- T-2b result (headless; interactive if run), and the saved fixture:
- T-2c: kit path; result if run, else "waiting for the operator":
- Q1–Q6: choice and reason:
- Tests added (names):
- Gate: suite summary lines (unset / made-up id); the falsified assertion; the scratch run; `ps`:
- What is not verified:
