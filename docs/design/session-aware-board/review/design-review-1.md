# Design review 1: session-aware board

Reviewed: `session-aware-board.md` at commit 5ee5ce3, against river-board 0.26.2 in the same worktree. Date: 2026-12-17.

While this review was written, commit a44ed0f recorded the person's ruling on D18's naming form (a,
`/river-board:board instance <name>`). It changes two lines of the note and nothing else. The review does not
reopen that ruling; R12 concerns its sentence "works at once, nothing to restart".

## Summary

Verdict: the direction is sound. Binding by conversation id (D11), one server per board (D13), boards only in project
folders (D17) and river-board's own code record (D14) answer the six losses, and most facts about 0.26.2 hold (list
below; corrections in R27). The lifecycle part is not ready to rule as written: two of its rules defeat the design's
own goals in a normal sequence of events (R1, R2), and several normal events have no rule yet (a fork, `/clear`, a
compaction, a stop or upgrade while waiters are connected, the period when 0.26.2 conversations still run).

Top 3 changes:

1. D14 and D18, make the code record safe. One launcher for the home that finds the instance from the binding
   before it picks the code (R1). An explicit `install --from` pins the record, so newer code cannot overwrite it
   (R2). Code is identified by folder, not by version, and the launcher has a fallback (R3, R4).
2. D11 and D10, cover every way a conversation's id or context changes. Bind in a foreground step at join, put the
   bind command in the fork message, decide `/clear`, give the board line again after a compaction, and register
   every hook event in the D14 release so that "one last restart" is true (R6, R7, R8, R16).
3. Simplify. Keep the live instance where the registry is today and put test instances beside it: no move and no
   new meaning for `RIVER_BOARD_HOME` (R11). Replace the empty-board exit with a bind step that names the board
   (R10). Let the launcher find a newly installed version itself, so no `board.py install` after an update (R13).

How this was checked:

- Verified by reading the code at 5ee5ce3: `board.py`, `board_server.py`, `board_hooks.py`, `board_platform.py`,
  `board_meters.py`, `board_explain.py`, `hooks/hooks.json`, `commands/board.md`, the cited parts of `SKILL.md`,
  `board.html`, `README.md` and `tests/`.
- Verified in Claude Code's documentation, fetched 2026-12-17 from `https://code.claude.com/docs/en/`: `hooks.md`,
  `plugins/loading.md`, `plugins/manifest-reference.md`, `plugins/cli-reference.md`, `cli-reference.md`,
  `env-vars.md`, `sessions.md`, `skills.md`, `statusline.md`, `interactive-mode.md`, `changelog.md`. Every quote
  below was matched against the fetched page text.
- One live check: the shell of a sub-agent printed its parent conversation's `CLAUDE_CODE_SESSION_ID`.
- One history check: `git show 2c91d2b` (0.24.1) for how its `wait` chose the project folder.
- Not done: the unit tests were not run; no `board.py` and no server was started; no Claude Code behaviour was
  tested beyond the one live check. Every finding marked "plausible" rests on reasoning from code or docs, not on
  a run.

## Findings

| Id | Decision | Severity | Kind | Confidence | Claim |
|---|---|---|---|---|---|
| R1 | D14, D18 | blocker | gap | verified (note's text) | A conversation bound to a test instance runs the live launcher, so live code runs the test board |
| R2 | D14, D18 | blocker | conflict | verified (note's rules) | "Write myself when newer" undoes a rollback, a development clone and a test instance's code record |
| R3 | D14, D16 | major | gap | verified (code) | A version number cannot tell a clone from the installed copy: no notice, no server replacement |
| R4 | D14 | major | gap | plausible | A newest version that does not start stops every conversation, the rollback command included, and can loop |
| R5 | D14, D16 | major | fact | verified (code) | The waiter is a long-lived process: it keeps old code and restarts the server from its own folder |
| R6 | D14, D10, order | major | conflict | verified (note, docs) | "One last restart" is not the last; D14 depends on a hook that ships later; six decisions have no place in the order |
| R7 | D11, D4, D6 | major | gap | verified (docs) | First join, fork, `/clear` and a backgrounded conversation start unbound or get a new id |
| R8 | D11 | major | gap | verified (command file), plausible | A routine `/board` can move a binding; the old board's waiter keeps running; `--project` and dead bindings have no rule |
| R9 | D1, D2, D11, D12 | major | conflict | verified (note's text) | Three records of name to conversation, no rule for a name that changes hands, one name per binding against D2 A |
| R10 | D15 | major | simplification | verified (skill text), plausible | The empty-board exit can loop and fire on a legitimate board; a foreground bind does the job |
| R11 | D18 | major | simplification | verified (code) | The one-time move breaks the period when 0.26.2 code still runs; live can stay where it is |
| R12 | D18 | major | gap | verified (docs, command file) | A named instance does not test `hooks.json`, the command file or skill loading; `instance` typed in an older conversation writes a card on the live board |
| R13 | D14 | major | simplification | plausible | The launcher can find a new installed version in the documented cache layout; `board.py install` after an update is not needed |
| R14 | D10, D15, D1, open questions | major | verification | docs verified, behaviour not tested | The "not verified" items: which are load-bearing, what the docs say, and four documented features the note does not use |
| R15 | D9, D8, D11 | major | conflict | verified (code) | D9's rule gives a false "no hook" under D8 B and for a conversation started outside the board's folder |
| R16 | D10, D14 | major | gap | verified (docs, file sizes) | After a compaction only the first 5,000 tokens of the skill stay; the re-read after an update is undone |
| R17 | D10, D11 | major | conflict | verified (code) | A closed tab can rejoin by itself; the closed state needs a durable field, and D10 needs D11 for the name |
| R18 | D14, D18 | major | gap | plausible | The launcher must not add a process or use exec: waiter liveness on POSIX, lost output on Windows |
| R19 | D12, D18 | minor | gap | plausible | The order of the two writes and the tie-break for two bindings are not stated |
| R20 | D16 | minor | simplification | verified (code) | Port, pid and state in the registry copy `server.json` and go stale after a crash |
| R21 | D15, D17 | minor | fact | verified (code) | "Open a board" is not a `board.py` command; the lock already keeps two servers apart |
| R22 | D11, D14 | minor | gap | verified (code) | The meters feed is a third entry point: found by folder, run from a copied file the code record never updates |
| R23 | D1, D7 | minor | gap | verified (code, docs) | `sessions` needs its own collection kind; `title` has no stated source and overlaps `meta/sessionLabels` |
| R24 | D3 | minor | simplification | verified (code) | A `moved` talk line wakes nobody; an answered item of kind `moved` wakes today's waiters |
| R25 | D5 | minor | fact | verified (code) | Under a plain parent a topic number is reused after the highest topic is deleted or raised |
| R26 | D8 | minor | verification | mixed | C works without B's mid-turn waiter; a sub-agent's shell carries the parent's id |
| R27 | several | minor | fact | verified | Twelve statements about 0.26.2 or Claude Code that are wrong or imprecise |
| R28 | Build and test | major | test | verified (note's text) | No test for mixed versions, the launcher, concurrency on the record, replacement with waiters, or id changes |

D13 (one server per board), D17 A, D6, D7 A and D5 A are sound as written, apart from the points above that name
them.

### R1. A conversation bound to a test instance runs the live launcher

- Scenario: the skill text is static, so it names one launcher path, the live one
  (`~/.claude/river-board/live/bin/board.py`). Conversation T joins with `/river-board:board instance w9-test`. Its
  next command is `python3 ~/.claude/river-board/live/bin/board.py status`. That launcher "reads the record" of
  the live instance and runs the installed code. The installed `board.py` then finds T's binding in
  `w9-test/sessions/` and works on the test board: it reads and writes it, and replaces its server when it is
  older. The worktree's code never runs for T's commands or waiter. Only the hooks reach it, because the note
  routes hooks through the binding. The reverse also happens: a conversation started with
  `RIVER_BOARD_NAME=w9-test` and later bound to the live board.
- Evidence: D14 "Launcher: `<instance>/bin/board.py`, a few lines that read the record and run that version's
  `board.py`"; "The skill says: run the launcher when it exists"; D18 "the instance needs no variable in the
  conversation's environment"; D16 "code under test never reaches a live conversation and live code never runs a
  test".
- Proposed change (D14, D18): one launcher per home, `<home>/bin/board.py`, not one per instance. It finds the
  instance first, in this order: the `--instance` argument, the binding of `CLAUDE_CODE_SESSION_ID`,
  `RIVER_BOARD_NAME`, live. Then it reads that instance's `code.json`. The hooks' hand-over uses the same function.
  Write the order in D18.

### R2. "Write myself when newer" undoes an explicit choice

- Scenario 1, rollback: 0.28.0 is bad and the person runs `board.py install --from <0.27.0 folder>`. Conversation A
  started under 0.28.0, so its Stop hook is 0.28.0's `board_hooks.py`. At A's next turn end that hook "checks [the
  record] at start and writes itself when its own version is newer". 0.28.0 is newer than 0.27.0, so the record
  names 0.28.0 again. The rollback lasted one turn.
- Scenario 2, test instance: `w9-test/code.json` names the worktree, whose `plugin.json` says 0.26.2. After the
  next release (0.27.0) is installed, the installed hook that runs for a test conversation is newer than the
  worktree and rewrites the test instance's record. The test now runs released code.
- Scenario 3, development: the live record names the fork's clone. An update installs a higher version; the first
  new conversation's hook moves the live board off the clone.
- Evidence: D14 "every `board.py`, hook and server run checks it at start and writes itself when its own version is
  newer or the recorded folder is gone"; "Rolling back: `board.py install --from <older folder>` points the record
  back"; `.claude-plugin/plugin.json:3` in the worktree (0.26.2).
- Proposed change (D14): `install --from` writes `pinned: true`. Automatic registration applies only to a record
  that is not pinned. `board.py install` with no `--from` clears the pin. `check` and `servers` print "pinned to
  <folder>". The cost row "A bad release reaches every conversation at once" then holds as written.

### R3. A version number cannot identify the code

- Scenario: the test instance's record names the worktree (0.26.2) and the conversation's skill came from the
  installed 0.26.2. D14's notice prints "when the launcher runs a newer one": same number, no notice, so the
  conversation follows the installed skill text while worktree code runs. A server that the installed 0.26.2
  started on that board is not replaced by the worktree's `board.py`, so the installed server and page serve the
  test. A version such as `0.27.0-dev` does not parse and "counts as not older", so it never replaces anything and
  is never replaced.
- Evidence: `board.py:125-141` (`version_tuple`, `older_than_plugin`), `board.py:188-191` (`connect` replaces only
  an older server). The server's ping already returns the path of its code: `board_server.py:686-687` (`"board"`).
- Proposed change (D14, D16): the record holds the code's resolved folder; the version is for display. A run hands
  over when its own folder differs from the record's. The notice prints when the skill's folder differs from the
  record's. A server is replaced when the folder in its ping differs from the record's, and only by a process whose
  own folder is the record's (an old waiter must never replace a server). The hand-over sets
  `RIVER_BOARD_HANDED_OVER=1`, and a run that sees it never hands over again, so a hand-over cannot loop. Say how an
  unreadable version compares.

### R4. A newest version that does not start

- Scenario: 0.28.0's `board.py` fails at import on this machine's Python. Its `SessionStart` hook registered it
  anyway, because the hook imports `board` only inside its functions (`board_hooks.py:120-126`). Every command
  through the launcher now prints a traceback. A waiter that wakes is started again through the launcher and ends
  at once; `SKILL.md:157-158` says "If it ends with any other error, say so once in the chat and start it again",
  so it is started again. The rollback, typed as the skill says (through the launcher), fails the same way. A
  second case: the recorded folder is gone (a test worktree was removed), and the launcher has no "else".
- Evidence: D14 "Launcher ... a few lines that read the record and run that version's `board.py`"; "A record that
  cannot be read: the run uses its own version" is said for hooks only.
- Proposed change (D14):
  - A version registers itself only from `board.py` or the server, after its imports succeeded, never from a hook
    alone.
  - The launcher falls back in this order when the record cannot be read, its folder is gone, or the target fails
    to import: the newest of "the versions seen before" whose folder exists, then the skill's own folder. The skill
    passes its folder on every command, written as `--from "${CLAUDE_SKILL_DIR}"`: Claude Code substitutes that in
    a skill's content (`skills.md`: "The directory containing the skill's `SKILL.md` file"). This replaces "each
    command passes the version its skill came from". The launcher prints one loud line when it falls back.
  - The launcher handles `install` itself, so a rollback never depends on the code it rolls back from.
  - `install --from` refuses a folder from before the first release that has the registry (for example 0.26.2):
    that code knows no binding and no instance.
  - The target's exit code and output pass through unchanged.

### R5. The waiter is a long-lived process

- Scenario A: `board.py servers --stop indigo-platform` while three waiters are connected. The server exits. Each
  waiter gets a connection error, sleeps 2 s, calls `connect`, finds no server and starts `board_server.py` from
  its own folder. The board is back 2 s later, on the code of whichever waiter was first. A waiter started before
  an update starts the old version's server.
- Scenario B: after an update, a waiter that has waited since yesterday keeps yesterday's waiter code until its
  next wake. Today the skill asks the conversation to restart it ("After a plugin upgrade, stop the running waiter
  and start a new one", `SKILL.md:154-155`); under D14 nothing tells the conversation that an update happened
  while it waits.
- Evidence: `board.py:739-745` (reconnect), `board.py:192-194` (`connect` starts `HERE / "board_server.py"`). The
  note, D14: "A conversation does not keep `board.py` loaded: every command, waiter and hook run is a new process".
- Proposed change: D14 says the waiter is the exception. D16: before a deliberate stop or replacement the server
  sends an event, as it sends `tabclosed` today. On `stopped` the waiter ends with a new exit code and "the person
  stopped this board". On `replaced` it ends as a wake with "start the waiter again", so the new waiter code loads.
  A waiter starts a server only through the launcher. `--stop` writes a stopped mark that `connect` respects until
  a `start`.

### R6. "One last restart" is not the last

- Scenario: D14 ships with the Stop hook only. Every conversation restarts once. Later D10 ships a `SessionStart`
  hook, and D14 says "Only a new kind of hook (D10's `SessionStart`) needs a restart", so every conversation
  restarts again, and until then D10 does nothing for the long-lived conversations it is for. D14 also says the
  record learns of a new version at "a new conversation's `SessionStart` hook (D10)", which is not built yet when
  D14 lands. The "Order" line places D14+D18, D11+D12+D15, D16+D17 and D1+D2+D7; D3, D4+D6, D5, D8, D9 and D10 have
  no place.
- Evidence: `plugins/loading.md`: "When a copied plugin updates mid-session, hook commands, monitors, MCP servers,
  and LSP servers keep using the previous version's path. Run `/reload-plugins` to switch hooks, MCP servers, and
  LSP servers to the new path."
- Proposed change: the D14 pull request registers every hook event the design needs, all on one dispatcher
  (`board_hooks.py <event>`) that hands over: `SessionStart` with the matcher `startup|resume|clear|compact|fork`
  (the five documented sources), `Stop`, and `SessionEnd`. An event the recorded code does not know is a no-op.
  D10 and the rest then arrive through the hand-over with no restart. Add the six missing decisions to the order;
  D9 and D10 come after D11 (R15, R17).

### R7. Four normal situations start unbound or change the id

- First join: the binding is written "when a waiter connects". Between `/board` and the first `wait`, commands
  still go by folder. A `cd` in between, the 12-17 pattern, ends in "No board here or in a parent folder".
- Fork: `--fork-session` gives a new id ("Sessions created with `/branch` or `--fork-session` get their own
  session IDs", `sessions.md`). D6 runs the fork command in the session's folder. For a session whose folder is a
  worktree the new conversation has no binding and no board above it: its first command refuses. Its inherited
  context also tells it to restart the waiters of every name the old conversation held.
- `/clear`: the id changes (`env-vars.md`: `CLAUDE_CODE_SESSION_ID` "is updated on `/clear`"). The same terminal is
  now unbound, with no sign. The old binding stays, and so may the old waiter (not tested).
- A conversation moved to the background, and `/branch`, fire `SessionStart` with source `fork` (`hooks.md`).
- Proposed change (D11): the binding is written by a foreground step at join, `board.py bind [<folder>] --session
  <name>`, which `/board` runs at a conversation's first use. It prints the board's title, folder, instance and
  open cards, so the conversation sees its board in the same turn. A waiter connect only refreshes `lastSeen`. D4:
  the first message to paste holds the bind command with the board's folder and instance, and says which name the
  new conversation holds and which it does not. `/clear`: question Q1.

### R8. Moving a binding

- Scenario 1: a conversation bound to indigo-platform's board works in another project folder that has its own
  board. The person types `/board` to read replies; with no argument that is the routine read
  (`commands/board.md:8`). D11 says "a deliberate switch is a `/board` in the other folder, which binds there". The
  conversation is now on the other board and its indigo-platform cards go unheard.
- Scenario 2: after a deliberate move from board A to board B, the waiter on A is still a running background task,
  and server A is not told. A reply on A wakes the conversation with A's items. Its `board.py update items <id>`
  now goes to B and is refused; a `set` writes a stray document on B.
- Scenario 3: the binding names a board folder that was deleted (a test scratch folder). No rule says what a
  command does.
- Proposed change (D11): `/board` never moves a binding without asking the person; the move is `board.py bind`.
  The waiter reads its binding again at each server ping (every 10 s, `board_server.py:54`) and ends with a message
  when the binding no longer names its board. Precedence: `--project`, then the binding, then the folder. A binding
  whose folder has no board is removed, the folder rule applies, and the command prints one line. Folders are
  compared with `same_folder` (`board.py:296-301`), not as text.

### R9. Name to conversation: three records and no rule for a takeover

- Scenario 1: worked example, step 3. The fork starts `wait --session river-board-mgmt` and "the board records the
  new Claude id for that name". Conversation d159aa24's binding and its own memory still say it is
  river-board-mgmt. At its next turn it starts that waiter again: refused with 409 while the fork listens (exit 3
  after 15 s), or accepted while the fork is busy in a turn. The name moves back and forth.
- Scenario 2: a start message pasted into a conversation that holds no name yet. D2 does not fire. D1 "records
  which conversation holds it" and nothing more, so the takeover is silent. The 12-16 13:32 case was caught by D2
  only because d159aa24 already held `genai-ingest`.
- Scenario 3: D2 A lets one conversation hold two names. The registry file `sessions/<claude id>.json` has one
  `session name`. The later waiter overwrites it, and the default session of `status` and `check`, and D10's line
  "naming its board session", change with it.
- Evidence: D1 A, D2 A, D11 A, D12 A; `claude_ids.json` (`board_server.py:363-371`) is a third record of the same
  pair.
- Proposed change: D1 adds the rule for a waiter that connects with an id other than `sessions/X.claudeId`: accept
  it when the old holder is not listening, show it on the page ("X: now <title>, was <title>, since <time>"), end
  the old holder's waiter for X with an event that gives the reason, and take X out of the old conversation's
  binding. D12: the binding holds a list of names, or D2 becomes B (question Q2). The `sessions` document replaces
  `claude_ids.json`. This also answers open question 1 for names.

### R10. The empty-board exit

- Scenario 1, loop: a conversation still on older skill text runs D15's code through the launcher. Its waiter ends
  with the new exit code. Its skill knows codes 2, 3 and 4 and says for any other "say so once in the chat and
  start it again" (`SKILL.md:157-158`). The waiter ends at once again. Each round is a turn.
- Scenario 2, a legitimate board: a second session joins a board that has no cards yet. The build plan's own check,
  "a throwaway board in a scratch folder with two Claude conversations", is this case.
- Scenario 3: "no cards at all" does not say whether archived cards count. After a tab close every card of a
  session is archived.
- What is left for the exit to catch: 0.26.2 refuses a folder without a board, and D11 sends a bound conversation
  to its board. The remaining case is a stray empty board left on disk by 0.24.1 or older, found by the folder rule
  from inside that folder.
- Proposed change (D15), two options:
  - A1, keep the exit: the message says "do not start the waiter again; ask the person"; "no cards" means no
    `streams` document, archived ones counted; a flag lets a conversation listen on an empty board after the person
    confirmed.
  - A2, recommended: drop the exit. The foreground bind step of R7 prints the board and its card counts, the waiter
    requires a binding or `--project`, and `board.py servers` lists boards with no cards so stray ones are removed
    once.

### R11. The one-time move, and where the live instance lives

- Scenario: after D18, conversation P has not restarted and still runs 0.26.2 from the cache. Any 0.26.2 server
  start writes `~/.claude/river-board/boards/<hash>.json` and creates `boards/` again beside `live/`. Under D18
  every folder in the home is an instance, so `board.py instances` lists "boards". P's `board.py boards` reads only
  the old folder. The home also holds `statusline.py`, `board_meters.py` and `wrapped.json`, written by
  `meters-setup` and named in the person's status line setting; the note says the folder holds "only `boards/`".
- Evidence: `board_server.py:899-928` (`registry_dir`, `register`); `board.py:1315-1318`, `board.py:1339`
  (`install_scripts`, the folder is `~/.claude/river-board`, not under `RIVER_BOARD_HOME`); `board.py:1173`.
- Proposed change (D18 A): the live instance is the home folder itself: `~/.claude/river-board/` with `boards/` as
  today plus `sessions/`, `code.json` and `bin/`. A named instance is `<home>/instances/<name>/`, recognised by an
  `instance.json` file. The binding lookup reads `<home>/sessions/<id>.json`, then
  `<home>/instances/*/sessions/<id>.json`. No move, `RIVER_BOARD_HOME` keeps its meaning, the tests and 0.26.2 keep
  working, and upstream (open question 3) sees no change to an existing variable. The cost rows "`RIVER_BOARD_HOME`
  changes meaning" and the one-time move go away.

### R12. What a named instance does not test

- Scenario 1: the pull request for D10 adds a `SessionStart` entry to `hooks/hooks.json`. A test conversation
  joined with `instance w9-test` has the installed plugin's hooks. The new entry is not registered, so the test
  cannot show that it works. The same holds for `commands/board.md` and for the skill as Claude Code loads it.
- Scenario 2: the person types `/river-board:board instance w9-test` in a conversation whose loaded command file is
  from before D18. That file says "With any other text: add a work stream to the board with that text as its first
  note" (`commands/board.md:21`). A card "instance w9-test" appears on the live board.
- Evidence: D18 "so a test conversation needs no `--plugin-dir`"; `plugins/loading.md`: an enabled `--plugin-dir`
  plugin "replaces a same-named installed marketplace plugin" for that session.
- Proposed change (D18): add a short table of what each route tests. An instance tests `board.py`, the server, the
  page and the bodies of hooks that are already registered. `hooks.json` (events, matchers, timeouts), the command
  file, `plugin.json` and skill loading need `claude --plugin-dir <worktree>/plugins/river-board` with an instance
  of its own. The naming form (ruled: a) stays. Its sentence "works at once, nothing to restart" holds only in a
  conversation that loaded the D18 release's command file: say so there, and in the release note say to restart
  or reload a conversation before its first `instance`. Question Q5.

### R13. Finding a new installed version without `board.py install`

- Scenario: the person runs `claude plugin update` and no `board.py install`. Every conversation is long-lived and
  none is new. Nothing of the new version ever runs: each hook is the old version's file and hands over to the
  record, which names the old version. The update reaches no conversation until one is started or restarted. This
  is the 12-16 state ("old code ran for a day") with more machinery.
- Evidence: `plugins/loading.md` documents the layout and the files: "`cache/<marketplace>/<plugin>/<version>/` |
  One directory per installed version of a marketplace plugin"; "Claude Code writes an `.orphaned_at` marker into
  the previous version directory"; "`installed_plugins.json` records each install with its `scope`, `installPath`,
  and `version`". D14 B's objection, "an internal file whose format may change", is weaker than stated: the file
  and these fields are documented.
- Proposed change (D14): when the record is not pinned and its folder has sibling version folders, the launcher
  takes the sibling with the highest version that has a readable `plugin.json`, a `skills/board/board.py` and no
  `.orphaned_at`. The own record stays for the pin, a clone and a rollback. `board.py install` is then needed only
  for those. Not tested: whether a new version folder is complete when it first appears; the import check of R4
  covers a partial one. Question Q4 asks whether the switch should be automatic.

### R14. The "not verified" items, and four documented features

| Item in the note | Load-bearing | What the docs say | Cheap check |
|---|---|---|---|
| D8 B: a background notice arrives mid-turn | Only for B. C works without it (R26) | Not stated for an interactive session | Start `sleep 15; echo woke` in the background, then six `sleep 10` commands in one turn; see where the notice lands. 5 minutes |
| D10: a `SessionStart` hook makes a conversation act with no message | Yes, for "deaf until asked" | Context only in a terminal. Two exceptions below (`asyncRewake`, `initialUserMessage`) | The two tests below. 15 minutes |
| Open question 4: `/reload-plugins` ends background tasks | Yes: D14's "no reload needed" and D9's remedy rest on it | Not stated | Start `sleep 600` in the background, run `/reload-plugins`, look at the task list. Also read the last line of the 12-16 waiter's output: `[killed]` means Claude Code ended it, "The session that started this waiter is gone" means the waiter's own check did (`board.py:746-748`) |
| Open question 5: `source: resume` and the session id | Yes, D10 | Confirmed: sources `startup`, `resume`, `clear`, `compact`, `fork`; `session_id` is a common field | Still open: whether VS Code starts a restored tab's process at start or when the tab is opened. A logging hook in a scratch project's settings shows it |
| Open question 6: old version folders are pruned | For a rollback target | Yes: removed 14 days after the `.orphaned_at` marker, skipping "a version that it sees a session on the same machine still using" | None needed |
| Open question 7: no install or update hook | D14 | None documented. `Setup` fires only with `--init-only`, `--init` or `--maintenance` | None needed |
| D18 b: a skill added mid-conversation is seen | No (b is not recommended) | Yes for `~/.claude/skills/`: "Claude Code picks up the change within the current session" | None needed |
| Not marked in the note: the id survives a compaction | Yes, D11: a board conversation compacts often | Not stated. `SessionStart` fires with source `compact` | Print `$CLAUDE_CODE_SESSION_ID` before and after `/compact`. 1 minute |
| Not marked: resume keeps the id | Yes, D11 | Yes for `--resume <id>`: `--fork-session` exists to "create a new session ID instead of reusing the original" | None needed |
| Not marked: a sub-agent's shell has the parent's id | D8 C, D11 | Not stated | Checked in this review: it has |

Four documented features bear on the open items. None was tested here.

- The Stop hook's input holds `background_tasks`: each in-flight task with its `type` and, for a shell task, its
  `command` (`hooks.md`, "Stop input"). The Stop hook can therefore see at every turn end whether a `wait` runs.
  With that it can tell the server "turn ended, no waiter", so the page's mark is a fact and not a one-minute or
  ten-minute guess, and it can answer `{"decision": "block", "reason": "start your board waiter: <command>"}`
  once, so the conversation starts it. This gives the conversation the sign that D15's problem statement asks for
  ("the conversation believes it waits"), also after a reload ended the waiter.
- `asyncRewake` on a command hook: "runs in the background and wakes Claude on exit code 2"; "An `asyncRewake`
  hook that exits with code 2 wakes an idle session immediately" (`hooks.md`). A `SessionStart` hook for `resume`
  that exits 2 when replies wait could wake a resumed conversation with no message from the person. The hook's
  `timeout` is enforced (default 600 s), so it suits a short check at start better than a waiter that runs for
  hours.
- `initialUserMessage` from a `SessionStart` hook is "used as the first user message in non-interactive mode with
  the `-p` flag and in Agent SDK, VS Code extension, and cloud sessions". The person's conversations are VS Code
  tabs. Whether it applies to a resumed tab is not stated.
- `SessionEnd` gives a reason (`clear`, `resume`, `logout`, `prompt_input_exit`, `other`). The board can record
  "conversation ended at <time>" at once. This is the fact stage 10 lacks ("a closed conversation leaves its name
  behind") and it answers part of open question 2.

Proposed change: before D10 and D15 are built, run three tests in a scratch project (hooks in that project's
`.claude/settings.json`): a Stop hook that saves its input while a background `sleep` runs; a `SessionStart` hook
with `asyncRewake` that exits 2 after 5 s, resumed in a terminal and in VS Code; a `SessionStart` hook that returns
`initialUserMessage`, resumed in VS Code. Write the results into D10 in place of "Not verified".

### R15. D9's rule gives a false "no hook"

- Scenario 1, D8 B: the waiter is started again mid-turn. Within one long turn waiter a connects, a reply ends it,
  waiter b connects. At b's connect the conversation "wrote stamped talk lines before its previous waiter
  connected" and "no turn has arrived from it since that previous connect", because the turn has not ended. The
  session gets `noHook: true` and the waiter prints "no river-board hook: restart this conversation" to a
  conversation whose hook works.
- Scenario 2: a conversation started in a worktree or in a subfolder of the board's folder. Today's hook posts only
  when its start folder holds a pointer, and only for a turn with text. It never posts, so D9 marks it, and the
  remedy, a restart, changes nothing.
- Scenario 3: the person set `RIVER_BOARD_NO_TURNS`. Marked for good.
- Evidence: `board_hooks.py:123-132`, `board_hooks.py:137-146`; `board_server.py:602` (a turn with no text is
  refused); D8 "the skill starts the waiter again right after reading a reply, before the work".
- Proposed change (D9): every hook run, `SessionStart` included, reports `{event, version, at}` for its
  conversation through the binding. `noHook` means: a waiter connected and no hook report exists for this
  conversation. A report clears it. This needs no reasoning about turns, is correct under D8 B, and is the same
  record as D14's "hooks too old" mark, so the two become one hook state per session: none, old, current. D9 lands
  after D11's hook lookup. The remedy text follows R27 b.

### R16. Compaction

- Scenario: `llm-evalutors` loaded the skill a week ago, then ran through an update (the notice made it read the
  new `SKILL.md`) and three compactions. After each compaction Claude Code gives it back the skill it loaded, the
  old one, cut to 5,000 tokens. The file it read on the notice was an ordinary read and is summarised away. The
  launcher prints the notice again, and the conversation reads 68 KB again.
- Evidence: `skills.md`: "Claude Code re-attaches the most recent invocation of each skill after the summary,
  keeping the first 5,000 tokens of each". `SKILL.md` is 67,877 bytes. 5,000 tokens is roughly its first 20 KB (by
  four characters per token; not measured). "Wake-up" is bytes 11,703 to 16,015. "Reading replies" starts at
  44,648 and "Several sessions on one board" at 62,471. So today a compacted conversation has already lost the
  rules of those sections.
- Proposed change: the `SessionStart` hook also handles `compact` and gives the board line again: board, session
  name, the launcher command, the waiter rule and its exit codes. A hook's context is capped at 10,000 characters
  (`hooks.md`). Every rule this design adds to the skill (launcher, notice, exit codes, the mid-turn waiter) goes
  into "Wake-up" or earlier. The update notice names a short file of what changed for sessions since the
  conversation's version, not the whole `SKILL.md`, and gives the folder to pass from then on (R4). Add "re-read
  after each compaction" to the cost table.

### R17. A closed tab that comes back, and D10's need for D11

- Scenario: session `zed` is in a turn, so it has no waiter. The person closes its tab: its cards are archived and
  the server keeps an end mark in memory for 600 s. The turn lasts 25 minutes, or an update replaces the server in
  between. At the turn's end `zed` starts its waiter from the board's folder. D11 removed its binding at the
  close, so the folder rule applies, the waiter connects, and the server writes a new binding. `zed` is back
  against the person's close. D10's guard, "start the waiter only when the board still has open cards it owns",
  is a line in the context and covers a resume only.
- Evidence: `board_server.py:56-58`, `board_server.py:561-562` (the mark is set only when no waiter was connected,
  and is kept in memory); D11 "Closing a session's tab or `board.py leave` removes the binding".
- Proposed change: the closed state is a field of D1's `sessions` document (`closedAt`), written by
  `/api/end-waiter`. A waiter that connects for a closed session gets `tabclosed` (exit 4) at any time. "Bring
  back to the board" on one of its cards, or an explicit `bind`, clears it. `END_MARK_SECONDS` and D10's guard
  line go away. D10 also depends on D11: in a folder whose board has several sessions, a hook can name "its board
  session" only by looking up the conversation id. Say so in D10 and in the order.

### R18. The launcher and the process tree

- Scenario, POSIX: the launcher starts the target as a child process. The waiter's parent is now the launcher and
  "the process above it" is the shell; Claude Code's process is no longer one of the two it watches
  (`board.py:549-556`). A clean exit of Claude Code stops a background task and the processes under it
  (`interactive-mode.md`), so this matters when Claude Code is killed or crashes: the waiter's own check is what
  ends it then. If the launcher and the shell outlive the conversation, the waiter stays connected and holds the
  name. The resumed conversation's waiter is refused (409), exits 3 after 15 s, and the skill tells it to ask the
  person for another name.
- Scenario, Windows: a launcher that uses `os.execv` ends at once there, since Windows has no exec
  (`board_platform.py:155`). The background task "finishes" with no output while the real waiter runs on, and exit
  codes 2, 3 and 4 never reach the conversation.
- Proposed change (D14): the launcher runs the target in its own process (for example `runpy.run_path`, with the
  target's folder first on `sys.path` and `sys.argv` set) on every system, and the note says that no process is
  added between the shell and `board.py`. The record and the launcher are written through
  `board_platform.replace` (`board_platform.py:227`), which retries on Windows. `hooks.json` keeps to forms that
  work in Git Bash and in PowerShell, which Claude Code uses on Windows when Git Bash is not installed
  (`hooks.md`): `${VAR:-default}` is Bash only.
- Related, D14 "Every run writes or refreshes [the launcher]": the old version's hook file runs first in every
  conversation that has not restarted. If it refreshes the launcher too, it puts its older launcher text back at
  every turn end. Rule: only the code the record names writes the launcher, and only when the content differs.

### R19. Two writes, and two bindings

- Scenario 1: D12 "The server writes both when a waiter connects". The server stops between the two. With the
  `sessions` document written first, the conversation is shown as holding the name but has no binding, and its
  next command from a worktree refuses.
- Scenario 2: D18 "binding in another [instance] removes the old binding". A stop between the write and the removal
  leaves two bindings for one id, and the lookup over `*/sessions/<id>.json` has no rule for which one wins.
- Proposed change: write the binding first, then the `sessions` document; the next connect repairs either. For a
  move, write the new binding, then remove the old. A lookup that finds two takes the one with the newer
  `lastSeen` and removes the other. State that code of a test instance may remove a binding in the live folder in
  this one case.

### R20. Port, pid and state in the registry

- Scenario: a server is killed. Its registry entry still says "running" with a dead pid. `servers` has to ping
  anyway.
- Evidence: `list_boards` already reads each board's `server.json` and pings it (`board.py:304-307`,
  `board.py:329-330`); the ping returns the version and the listening sessions (`board_server.py:686-687`).
- Proposed change (D16): `servers` computes port, pid, state, version and listening sessions at the time of the
  call. The registry entry gains nothing, or only the last start.

### R21. "Open a board" as a command

- Scenario: D15 says "No command but opening a board writes a `board.json`" and wants a test. Today no `board.py`
  command writes a local pointer. The conversation writes the file by hand (`SKILL.md:84`, `SKILL.md:104`). D17
  adds an instance to that file, again by hand.
- Evidence: `parse_arguments` (`board.py:1443-1482`) has no open command; `join` writes only a `joined` pointer
  (`board.py:352`).
- Proposed change: a `board.py open --title <t> --session <name>` writes the pointer with the instance, refuses a
  folder that has one, and is the one place the rule is tested. A pointer with no instance counts as live. D17's
  reason "so two servers never share one `.claude/board/server.json`" is already true through `server.lock`
  (`board_server.py:977-980`); the reason to keep the rule is that a test instance's `board.py` would otherwise
  replace and drive the live board's server.

### R22. The meters feed

- Scenario: a bound conversation works in a worktree. Its commands and hooks reach the board (D11). Its status
  line feed looks for `.claude/board.json` in `workspace.project_dir` or the current folder, finds none and writes
  nothing. The feed also runs `~/.claude/river-board/board_meters.py`, a copy made when `meters-setup` ran, which
  the code record never replaces.
- Evidence: `board_meters.py:42`; `board.py:1315-1318`; `board.py:1489-1490`.
- Proposed change (D11, D14): name the feed as the third entry point. Either it looks up the binding by
  `session_id` and loads `board_meters` from the recorded code, or the note says it stays by folder. The feed's
  input also carries `session_name` (R23).

### R23. The `sessions` collection, `title` and `held`

- Scenario 1: `sessions` is added as an ordinary collection. Any client can write it through `/api/write`, and it
  goes into `snapshot.json`, a restore and the folder the read-only copy for claude.ai is built from, with
  conversation ids and absolute folders. Added as a private collection like `turns`, it is not served and not on
  the event stream, so the page cannot show it.
- Scenario 2: D1 says `title` is "set by the person, or the `-n` name", and the worked example shows a generated
  title ("Instrumentation framework support worktree"). The server learns neither from a waiter. Hooks get
  `session_title` only for a custom title; the status line input has `session_name`, which is the custom name or
  else the generated title. D7 A's offer of "the conversation's display name" has the same gap.
- Evidence: `board_server.py:45-50`, `board_server.py:406`, `board_server.py:538-539`, `board_server.py:696-698`;
  `snapshot.py:17`; `mirror.py:15`, `mirror.py:73`; `hooks.md` ("That title isn't a custom title and doesn't
  appear in `session_title`"); `statusline.md` (`session_name`).
- Proposed change (D1): `sessions` is a third kind: written by the server only, sent to pages, outside
  `snapshot.COLLECTIONS`. The title comes from the meters feed's `session_name` when the feed is set up, else from
  `session_title` of a hook, else it is empty. Say how it relates to `meta/sessionLabels`, the label of at most 20
  characters the person already gives a session tab (`board_server.py:334-339`): one of the two, or the label
  first. Define `held`, which D12 uses and D1 does not list.

### R24. Waking the new owner of a moved card

- Scenario: the page writes `owner` and a talk line of kind `moved`. The new owner's waiter does not wake: it wakes
  for an unread answered item, a due card, a compact or a mirror request. If the waiter is changed to wake for "a
  card that arrived", it needs a stamp, or it wakes again as soon as it is restarted.
- Evidence: `wake_reasons` (`board.py:653-660`); `unseen` (`board.py:363-369`).
- Proposed change (D3): the move writes an item on the card: kind `moved`, status `answered`, `repliedAt` now,
  with the line "Moved from X to Y by you". Today's waiter wakes for it, the `seenAt` stamp closes it, and a new
  owner on older code wakes too. No new waiter code.

### R25. Topic numbers under a plain card

- Scenario: W9 has topics W9.1 and W9.2. W9.2 is raised to a card (or deleted). The next topic is numbered W9.2
  again, so two things carried that label in the transcript and the log.
- Evidence: `board.py:1070-1072`, `board.py:1080`: the next `sub` is one more than the highest existing child's
  and `repeat.lastSub`, and `lastSub` is written only for a parent that has `repeat`. The skill promises "a number
  is never given twice" (`SKILL.md:193-197`).
- Proposed change (D5): a `lastSub` on a plain parent, which is a new field against "No new field", or the note
  says that a topic number can be reused.

### R26. D8: C without B, and sub-agents

- C's benefit, a session that stays free to answer, comes from short turns: the waiter starts again at each turn's
  end, as today. B's mid-turn waiter adds to it only inside one long turn, and rests on the one item the docs do
  not confirm. If the test fails, C stands without B. B also causes R15's false mark.
- A sub-agent's shell carries the parent's `CLAUDE_CODE_SESSION_ID` (checked). Under D11 its commands follow the
  parent's binding from any worktree, and its talk lines are stamped as the parent's. The skill's rule "Only the
  main session runs [the waiter], not a subagent" (`SKILL.md:156`) cannot be checked by id.
- Proposed change (D8): say that B is optional inside C, and that the Stop hook's `background_tasks` lists a
  running sub-agent, which gives the page's "busy" a fact (R14).

### R27. Statements to correct

| # | Where | The note says | Code or docs say | Change |
|---|---|---|---|---|
| a | "What exists today", open question 6 | `claude plugin update` "keeps the old one" | The old folder is removed 14 days after the update, unless a session on the machine still uses it (`plugins/loading.md`) | State it. A rollback target inside the cache lasts 14 days |
| b | D9, D14 | A conversation has no hook "until it is restarted"; "only a restart does" | `/reload-plugins` reloads hooks: "Reloaded: N plugins · N skills · N agents · N hooks" (`plugins/cli-reference.md`); a plugin update "loads in your next session, or after you run `/reload-plugins`". Not tested here | Test once; the remedy offers `/reload-plugins` and a restart |
| c | D14 | "`hooks.json` has to name `${CLAUDE_PLUGIN_ROOT}`" | A hook command may name any path. `${CLAUDE_PLUGIN_DATA}` is "created on first reference and kept across plugin updates" and resolves in hook commands (`plugins/manifest-reference.md`) | "Names it as the fallback". Option: the command tries a file in the data folder first, so the hand-over code itself can be fixed without a restart |
| d | D18 | `~/.claude/river-board/` holds "only `boards/`" | Also `statusline.py`, `board_meters.py`, `wrapped.json` after `meters-setup`, at a fixed path (`board.py:1315-1318`, `board.py:1339`) | See R11 |
| e | D18 | "`board_explain.py` passes only listed `RIVER_BOARD_*` variables" | It passes none and sets `RIVER_BOARD_NO_TURNS`; a test asserts `RIVER_BOARD_HOME` is absent (`board_explain.py:43-46`, `tests/test_explain.py:102-104`) | Reword. `RIVER_BOARD_NO_TURNS` must also silence the new hooks and the self-registration in Explain's child |
| f | D17 | A refusal "so two servers never share one `server.json`" | `server.lock` already ensures it (`board_server.py:977-980`) | See R21 |
| g | Stage 1, D15 | "`/board` ... writes `.claude/board.json`" | The conversation writes it by hand; no command does (`SKILL.md:84`) | See R21 |
| h | "What exists today" | No row for tab labels; "not listening" for any session | `meta/sessionLabels` exists (`board_server.py:334-339`); the mark is only for a session that owns an open card (`board.html:617`) | Add both |
| i | Stage 6 | The hook "finds the board from `CLAUDE_PROJECT_DIR` or `cwd`" | It takes that folder as it is, with no upward search (`board_hooks.py:123-132`, `board.py:1489-1490`): a conversation started in a subfolder of the board's folder sends no turns either | Add the subfolder case to "Failed" |
| j | D14 | "every command, waiter and hook run is a new process" | See R5 | See R5 |
| k | D15 | "A conversation reads a waiter's output only when it ends" | It is prompted only then; it can read a running task's output | Reword |
| l | D12 | `held` | Not defined in D1 | See R23 |

### R28. Build and test: gaps

- Mixed versions: no test runs 0.26.2's `board.py` (git e1ff9ae) against the new server, or the new `board.py`
  against a 0.26.2 server: wait, a write, `status`, `boards`. This is the state of every machine from the D14
  release until each conversation has restarted. Keep the 0.26.2 client as a test fixture.
- The launcher: no test for the fallback, the pin, a clone with the installed version's number, or the exit code.
- Concurrency: no test starts several runs at once against `code.json`, the launcher file and one binding.
- Replacement: no test replaces or stops a server while a waiter of older code is connected (R5).
- Id changes: D11 is tested by one `cd` case. A fork, `/clear`, a compaction and a resume are not. All of them can
  be unit tests that set `CLAUDE_CODE_SESSION_ID` in the environment of `board.py` and feed `board_hooks.py` a
  saved hook input for each source; the tests already control that variable (`tests/test_board.py:4999`).
- "A check on a throwaway board ... with two Claude conversations" for every pull request meets D15's exit (R10).
- Formats: `code.json` and the binding files need a format number, so a rolled-back version does not misread files
  a newer one wrote.
- Order: see R6. D9 and D10 after D11; the hook events of D10 in D14's pull request.

## Facts checked and correct

- `claude_ids.json`: written when a waiter connects, read only for the meters (`board_server.py:363-371`,
  `526-533`, `688-691`).
- `sid` and `sidAt` on Claude's talk lines, `sid` on kept turns (`board.py:251-262`, `board_server.py:595-622`).
- A second waiter under a name is refused with 409 and exits 3 after 15 s; exits 2 and 4 as described
  (`board_server.py:524-525`, `board.py:726-748`).
- "Not listening" after one minute, ten while busy, counted in the page's memory (`board.html:598-620`).
- Closing a tab archives the open cards with `owner` kept and ends the waiter; refused for the home session
  (`board.html:3251-3259`, `board_server.py:551-563`). The end mark lasts 600 s in memory.
- The server never checks `owner` (`board_server.py:410-468`).
- `parent` and `sub` are checked on any card, `new-card --parent` works under a card with no `repeat`, the owner
  defaults to the parent's, and the page's line for a missing parent says "From a recurring card that is gone"
  (`board_server.py:283-296`, `board.py:1059-1088`, `tests/test_board.py:6089`, `board.html:1611`).
- The upward search for `.claude/board.json`, its stop at the home folder's parent, and the refusal that starts
  and writes nothing (`board.py:1485-1511`).
- The registry: one file per board, written at every server start, no port, pid or token; `boards` drops an entry
  whose folder has no local board; `RIVER_BOARD_HOME` replaces the folder and the tests set it
  (`board_server.py:899-928`, `board.py:310-332`, `tests/test_board.py:88`).
- One server per project, idle exit after 30 minutes, replaced only when older (`board_server.py:971-980`,
  `board.py:183-203`).
- The Stop hook: what it posts, where it looks, its silence, `${CLAUDE_PLUGIN_ROOT}` in `hooks.json`
  (`board_hooks.py:135-170`, `hooks/hooks.json:5`).
- The 12-17 case, step 4: 0.24.1's `wait` took the folder it ran in and started a server there (git 2c91d2b);
  0.26.2 refuses.
- The header chip says "away", "running" or "listening" for the home session only; another session's card says
  "reads replies at its next turn" (`board.html:2238`, `board.html:1761`).
- Claude Code: `--resume`, `--fork-session` and `-n` exist; `CLAUDE_CODE_SESSION_ID` is set for shell commands and
  hooks and equals the hook input's `session_id`; a running conversation's hooks stay on the version it loaded;
  background tasks end with the process and are not restored on a resume; no install or update hook exists.

## Questions for the person

Only what the author cannot settle. Each lists the options and their effect.

**Q1. `/clear` in a conversation that is a board session.**

| Option | Effect on `llm-evalutors` after `/clear` |
|---|---|
| A. The new conversation takes over the session | The hook tells the fresh conversation it is `llm-evalutors` on indigo-platform and it starts the waiter. It knows the cards only from the board. Needs the end and the start of the two ids paired inside one process |
| B. The session is marked ended (recommended) | The page shows "`llm-evalutors`: conversation cleared at 10:42", and its waiter is ended. The person types `/board` in the fresh conversation to take the name again. One explicit step, no hidden link between two ids |
| C. Nothing, as the note | The terminal is unbound with no sign; the page says "not listening" after one or ten minutes |

**Q2. One conversation, several names (D2), now that a conversation is bound by its id.**

| Option | Effect on the 12-16 13:32 paste into d159aa24 |
|---|---|
| A. Warn (the note) | The paste works. The chip shows "river-board-mgmt, genai-ingest: same conversation". The binding holds a list of names; `status`, D9's mark and D10's line handle several names per conversation |
| B. Refuse (recommended once D3 exists) | The paste fails at once in d159aa24: "this conversation is genai-ingest on this board". One name per conversation and per binding. A person who wants both sets of cards in one conversation moves the cards (D3) |

**Q3. A name that another conversation held.**

| Option | Effect on the fork that takes `river-board-mgmt` |
|---|---|
| A. Accept when the old holder is not listening, and show it (recommended) | The fork listens. The page shows "river-board-mgmt: now w9-session-design, was Instrumentation framework support worktree, since 14:02". The old conversation's next waiter under that name ends with that reason |
| B. Refuse unless asked | The fork's waiter ends with "river-board-mgmt belongs to another conversation"; the fork message must carry a take-over flag |

**Q4. How a new plugin version reaches running conversations.**

| Option | Effect after `claude plugin update` to 0.27.0 |
|---|---|
| A. Automatic (recommended) | `llm-evalutors`' next command runs 0.27.0 and prints the notice. No step by the person. A release that does not start falls back (R4); one that starts and misbehaves reaches every conversation until pinned back |
| B. Gated, as the note | Nothing changes until `board.py install`. Forgetting it leaves every long-lived conversation on old code, as on 12-16 |
| C. A, and the page shows "river-board 0.27.0 in use since 10:42 (was 0.26.2)" with a pin control | As A, with the switch visible and reversible from the page |

**Q5. Where test conversations run.**

| Option | Effect on testing D10's pull request (a new `SessionStart` hook) |
|---|---|
| A. Any VS Code tab joined with `instance <name>` (the note) | Cannot test it: the new hook is not registered. Tests `board.py`, the server, the page and existing hooks' bodies |
| B. A terminal conversation started with `--plugin-dir <worktree>` and its own `RIVER_BOARD_HOME` | Tests everything. D18 shrinks to D18 B, with no lookup across instances |
| C. Both (recommended) | A for day-to-day checks; B required for a pull request that touches `hooks.json`, the command file or `plugin.json`. D18 says which |

## Suggested test per decision

| Decision | Test that would catch a regression |
|---|---|
| D1 | Waiters connect as X with id C, then with id D while C is not listening: `sessions/X.claudeId` is D, the page data holds the "was C" notice, C's binding no longer names X; `snapshot.json` and the mirror folder hold no `sessions` |
| D2 | A waiter connects as Y with an id that already holds X: (A) both names are on one chip and `check` names it; (B) it is refused with its own exit code and message, at once |
| D3 | A move to Y wakes Y's waiter once (also a waiter from 0.26.2's code); after the `seenAt` stamp a restarted waiter stays; a reply on the card no longer wakes the old owner |
| D4 | The bind line of the fork message, run with a new `CLAUDE_CODE_SESSION_ID` from a folder with no board above it, reaches the board, and the card's owner becomes the new name |
| D5 | Raise or delete the highest topic, add a topic: the number is not reused (or is, as the note then says); a raised topic passes `child_problem` and has the next card number |
| D6 | A waiter started from a subfolder records that folder; the fork command names it |
| D7 | With the home name held by another conversation, a foreground check answers "held by <title>" in under a second, and no card without an owner is written |
| D8 | A waiter restarted twice inside one turn sets no `noHook`; the mid-turn test of R14 is recorded in the note |
| D9 | A conversation with stamped lines and no hook report is marked at its next waiter connect; any hook report clears it; a conversation started in a worktree with a working hook is not marked |
| D10 | `board_hooks.py session-start` with a saved input per source: `resume` and `compact` for a bound id print the board line with the launcher command; an unbound id, a closed session and `RIVER_BOARD_NO_TURNS` print nothing |
| D11 | The 12-17 case: a write from the board's folder, `cd` to a sibling folder with no board, then `wait`: it connects to the bound board. Also: a folder with another board prints one line and the bound board wins; a binding whose folder is gone falls back and says so |
| D12 | Stop the server between the two writes: the next connect repairs both; two binding files for one id: the newer wins and the other is removed; `boards` lists each board's sessions and whether they listen |
| D13 | Two boards, two servers: replacing one leaves the other's waiter connected and its `server.json` unchanged |
| D14 | The launcher with a stub `board.py` per folder that prints its folder: a skill folder with the same version number hands over and prints the notice; a pinned record survives a run of newer code; a target that fails to import falls back with one loud line; an unreadable record uses `--from`; the exit code passes through; the waiter's parent pid is the shell's |
| D15 | If kept: a waiter of a session other than home on a board with no `streams` document ends with the new code and a message that says not to start again; a board with only archived cards listens. If dropped: `bind` prints the board and its counts, and an unbound `wait` outside a board folder refuses |
| D16 | `servers --stop <board>` with a waiter connected: after 5 s no server answers and the waiter ended with the stop code; `--upgrade` with a waiter of older code connected: the ping then reports the record's folder |
| D17 | A run of instance X in a folder whose pointer names instance Y refuses, and the folder tree is byte-identical before and after; a pointer with no instance counts as live |
| D18 | With no variable set, a conversation id bound in `w9-test` makes the launcher run the test instance's code folder (stub prints it), and an unbound id runs the live one; 0.26.2's `board.py boards` still lists the live boards afterwards |
