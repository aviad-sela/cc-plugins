# Session-aware board

Status: draft for discussion. Nothing here is built.

## The problem

A board's card belongs to a session *name* (`streams.owner`). The name belongs to whichever Claude Code process runs
`board.py wait --session <name>`. Nothing ties the name to one conversation, so:

- a reply goes to whatever conversation started that name's waiter, not to the tab the person meant;
- one conversation can hold several names, and a name can move to another conversation without anyone seeing it;
- a card cannot be moved to another session from the page, and nothing carries its context across;
- a card has no sub-topics.

A real case on one board (2026-12-16): the person opened a conversation "River-board management board" to run two
cards, but pasted its start message into another conversation, "Instrumentation framework support worktree". The board's
record of names then read:

```
genai-ingest      -> d159aa24  (Instrumentation framework support worktree)
river-board-mgmt  -> d159aa24  (the same conversation)
indigo-platform   -> 916275f6  (Indigo-core PR 28 plugin_context)
```

Nothing on the page showed that both names lead to the same conversation.

## What exists today (0.26.2)

| Need | Today | Where |
|---|---|---|
| Card shows its session | Session chip on every card when 2+ sessions share the board | `board.html` `ownerChip`, `cardSession` |
| Pick a session for a new card | New work stream form, Session choice: live waiters + card owners + home | `board.html` `sessionNames` |
| Name to conversation | `.claude/board/claude_ids.json`, name to Claude session id, written when a waiter connects; used only for the meters | `board_server.py` `open_stream`, `/api/meters` |
| Who wrote a line | Claude's `talk` lines carry `sid`, `sidAt`; saved `turns` carry `sid` | `board.py` `stamp_session`, `board_server.py` `keep_turn` |
| Second waiter, same name | Refused (409); the waiter exits with code 3 | `board_server.py` `open_stream` |
| A session not listening | Marked "not listening" on its chips and tab after a minute with no waiter (ten while busy: a running card or a reply not closed). The page counts from when it saw the waiter leave; nothing is stored | `board.html` `notListening`, `isBusy` |
| Close a session's tab | The x on another session's tab archives its open cards, `owner` kept, and ends its waiter (exit code 4). Refused for the home session | `board.html`, `board_server.py` `end_waiter`, `/api/end-waiter` |
| Change a card's owner | Only a plain write of `owner`; the server never checks it; the page cannot change it | `board.py` `owns` |
| Move with a handoff, fork | None | |
| Cards under a card | Result cards of a recurring card: `parent` and `sub`, numbered `W57.1`, owned by the parent's session by default. The server checks `parent` and `sub` on any card. The page shows a "From W57 …" line under the result card; the parent lists none of them | `board_server.py` `child_problem`, `board.py new-card --parent`, `board.html` `markSchedule` |
| A session in a subfolder | `board.py` finds the nearest `.claude/board.json` from the current folder up, as git finds a repository; with none it refuses | `board.py` |
| A session in another folder | `board.py join <folder> --session <name>` | `board.py` `join` |
| Boards on this machine | `~/.claude/river-board/boards/<hash>.json`, one per board: folder, title, home session, start time. Written at every server start; `board.py boards` lists them and drops an entry whose folder has no board | `board_server.py` `register`, `board.py` `list_boards` |
| Which code a conversation runs | The skill says to run `<this skill's folder>/board.py`, the folder of the version the conversation loaded. `claude plugin update` adds a version folder to the plugin cache and keeps the old one; a running conversation keeps its folder, and its hooks, until it restarts or runs `/reload-plugins` | `SKILL.md`, `hooks/hooks.json` (`${CLAUDE_PLUGIN_ROOT}`) |
| An older `board.py` meets a newer server | Works, and nothing says so: `board.py` replaces only a server older than itself | `board.py` `older_than_plugin`, `connect` |

Claude Code already offers what a move or a fork needs: `claude --resume <id>` continues a conversation,
`--fork-session` makes a new conversation from it, and `-n <name>` gives a conversation a display name.

## How sessions lost the board (2026-12-16 and 17)

Six times in two days a session stopped hearing its cards, or never started. Each was found only when the person
asked the conversation why it did not answer.

| When (UTC) | What happened | Cause | Would have prevented it |
|---|---|---|---|
| 12-16 13:32 | The start message for `river-board-mgmt` was pasted into the wrong conversation (d159aa24), which then held two names | A name belongs to whichever conversation starts its waiter | D1, D2, D11 |
| 12-16 | The `testing` conversation (a8c6056c) wrote 47 talk lines and 0 turns reached the board | Its process started under 0.9.0; Claude Code registers a plugin's hooks only at process start | D9, D14 |
| 12-16 | `/reload-plugins` in `river-board-mgmt` ended its waiter; replies waited until the person asked | The waiter is a background task of the conversation; a reload stopped it | D14 (no reload needed), D10 |
| 12-16 | A VS Code restart ended every waiter; `river-board-mgmt` stayed deaf until asked | A resumed conversation starts its waiter only at its next turn | D10 |
| 12-16 16:09 | A board server started in `indigo-worktrees/os-prep-references/indigo-plugin-base` (registry entry; the folder is gone). Which conversation, not verified | Same as the next row, as far as the registry shows | D11, D14 |
| 12-17 09:50 | `llm-evalutors` listened for 51 minutes on an empty board it had just made; its T2 and T7 replies went unread | Below | D11, D14, D15 |

The last case, step by step, from that conversation's transcript (b2bb8234) and the processes:

1. 09:50:43: it wrote to its card with `cd /Users/sela/workspace/git/ops/indigo-platform; python3 <cache>/0.24.1/.../board.py ...`. Correct board.
2. 09:50:47: Claude Code put its shell back in its last folder, `indigo-worktrees/evaluator-try/indigo-core/packages/evaluation/src/indigo/evaluation`.
3. 09:50:56: it started `python3 <cache>/0.24.1/skills/board/board.py wait --session llm-evalutors` with no `cd`.
4. 0.24.1 took the current folder as the project. It found no board there, started a new server (port 49588) and
   wrote an empty `.claude/board/` and a registry entry. The waiter followed that empty board.
5. The real board (port 56452, 0.26.2) had no waiter for `llm-evalutors`: the page marked it "not listening", and
   its replies `zpxp24gzuc8y914tdcec` (T2) and `vlx5exq87va4kwemktsw` (T7) stayed unseen. The conversation believed
   it was listening.
6. 10:41:50: the person asked "did you receive W12 latest asks?". The conversation stopped the stray processes,
   removed the folder and restarted its waiter from `indigo-platform`.

0.26.2 refuses step 4 (it looks for the board from the current folder up and exits with "No board here or in a
parent folder"), but the conversation ran 0.24.1: the plugin cache held only 0.24.1 until `claude plugin update`
on 12-17, and a running conversation keeps the version it loaded. With 0.26.2 the same start would have failed
loudly instead of silently, and still not reached the board: `indigo-worktrees` is not under `indigo-platform`.

What the six share: a conversation finds its board by the folder its shell happens to be in, finds its code by the
folder its skill was loaded from, and listens through a background task that its own process can lose. All three
drift without a sign to the conversation.

## Model

```
instance (live, or a test instance, D18)
  └── board (one per project folder the person picks, e.g. indigo-platform/.claude/board, D17)
  └── session (one Claude conversation: id, name, folder, title), bound to the board by its conversation id
        └── card (owner = session name)
              └── topic card (parent = card id), can be raised to a top-level card
```

A session owns many cards. Its context spans exactly the cards it owns. Moving a card moves its replies, and the new
owner reads the card's transcript and saved turns to pick up its context. A conversation belongs to one board at a
time, wherever its shell goes.

## Lifecycle, end to end

Each stage: what happens today (0.26.2), what failed, and the decision that changes it.

| Stage | Today | Failed | Proposed | Decision |
|---|---|---|---|---|
| 1. Open a board | `/board` in a folder writes `.claude/board.json` (`mode: local`) and starts the server; the server lists the board in `~/.claude/river-board/boards/` | A board was also made as a side effect, by 0.24.1's `wait` in a worktree | Only "Open a board" makes one (0.26.2 already refuses elsewhere), only in a project folder the person picks, in one instance | D15, D17, D18 |
| 2. Server | One per board, started by any `board.py`, ends after 30 min with no page and no waiter, replaced by a newer `board.py` | - | Kept, one per board; all listed, upgraded and stopped from one command | D13, D16 |
| 3. A conversation joins | `/board` or "work on the board as X" starts `wait --session X`; the server records name to Claude id in `claude_ids.json` | Wrong conversation took a name; an unnamed one claimed the home name | The server records a `sessions` document per name and the binding per conversation in its instance, chosen once at join | D1, D2, D7, D11, D18 |
| 4. Binding: where a command goes | The folder the shell is in, or its nearest parent with a pointer; `join` for other folders | The shell's folder drifted into a worktree | The conversation's id decides; the folder only for a conversation not yet bound | D11 |
| 5. Listening | A background waiter, ended at every wake, started again at the turn's end; exit 2 (session gone), 3 (name held), 4 (tab closed) | Waiter on the wrong board; waiter killed by reload or restart; nothing told the conversation | The waiter names its board and refuses one it is not bound to | D15, D8, D10 |
| 6. Hooks | Stop hook sends each turn's text; registered at process start, from `${CLAUDE_PLUGIN_ROOT}`; finds the board from `CLAUDE_PROJECT_DIR` or `cwd` | No hook in an old process; a conversation started in a worktree sends no turns | Detect a missing hook; the hook finds the board by binding | D9, D11 |
| 7. Plugin update | New version folder in the cache; running conversations keep the old one until a restart or `/reload-plugins` | Old code ran for a day after the newer server was up; reload ended a waiter | river-board's own code record and a launcher outside the cache; a notice to re-read the skill | D14 |
| 8. Restart or resume | Waiters die with the process; a resumed conversation listens only after its next message | Deaf until asked | A resume hook; "not listening since" with the remedy | D10 |
| 9. Cards move between sessions | Only by a plain `owner` write | - | Move, fork, topics | D3, D4, D5 |
| 10. Leave or end | Closing a tab archives the cards and ends the waiter (exit 4); a closed conversation leaves its name behind | The binding of a gone conversation lingers | Closing a tab or `board.py leave` removes the binding; how long a gone conversation's binding stays is open question 2 | D11 |

## Decisions

Each decision lists its options. The recommendation is first.

### D1. What identifies a session

- **A. The name stays the identity; the board records which conversation holds it.** A new `sessions` collection, one
  document per name: `claudeId`, `folder`, `title` (set by the person, or the `-n` name), `firstSeen`, `lastSeen`.
  The server writes it when a waiter connects (it already learns the Claude id there). Cards keep `owner`. Whether a
  session listens stays the page's "not listening" mark; `lastSeen` adds since when, kept across page reloads.
- B. The Claude conversation id becomes the identity, and the name a label. Every `owner` becomes an id. Larger change;
  an id is unreadable on a card, and a fork changes it.

### D2. One conversation, several names

- **A. Warn, don't refuse.** When a waiter connects with a Claude id that already holds another name, the page shows both
  names on one session chip ("river-board-mgmt, genai-ingest: same conversation") and `board.py check` names it.
- B. Refuse the second name (like the duplicate-name 409). Strict, but blocks a person who means it.

### D3. Moving a card to another session

- **A. Move from the page, the new owner catches up from the board.** A "Move to session" control on the card header
  lists the sessions (D1). It writes `owner` and a `talk` line of kind `moved` ("Moved from X to Y by you"). The new
  owner's waiter wakes for a card that arrived, and the skill tells it to read the card's blocks, transcript and saved
  turns before acting. No cooperation needed from the old owner.
- B. Two-step move with a handoff written by the old owner: the page asks the old owner for a handoff line, then moves
  the card. Better context, but stalls when the old owner is not running.
- A can add B's handoff as an option later.

Closing a session's tab (0.26.1) archives its open cards with their `owner` kept, and "Bring back to the board"
returns each to that same owner, whose waiter was ended. With A, the close dialog also offers "Move its open cards
to <session>" in place of archiving them.

### D4. Forking a card's work into a new conversation

The board cannot start Claude Code. It can give the person the exact command:

- **A. A "Fork into a new session" control that shows the command**, for example
  `claude --resume d159aa24-... --fork-session -n w9-session-design`, and the first message to paste, which names the
  card. When the new conversation starts its waiter under the new name, the card moves to it (D3).
- B. Only document the command in the skill.

### D5. Topics under a card

A card already can carry `parent` and `sub` (0.25.0, for a recurring card's result cards): it is numbered under its
parent (`W9.1`), the server checks both fields on any card, `board.py new-card --parent` makes one, and its owner
defaults to the parent's. A topic reuses that; it differs from a result card by having no `run`.

- **A. A topic is a card with `parent` and `sub`, drawn as result cards are today.** It has its own items,
  transcript, pins and owner, and its "From W9 …" line leads back. Added: the parent lists its topics
  (`W9.1 Pin rendering`), the back line for a parent that is gone stops saying "recurring card", and "Raise to a
  card" clears `parent` and `sub` and gives the next card number. No new field.
- B. As A, but topic cards are drawn inside their parent, collapsed, and not in the card list. Tidier, and a larger
  page change that result cards would then need too.
- C. A `topic` field on items and talk lines. Lighter, but a topic then has no state, no blocks and no owner of its own.

### D6. Folder and memory

A conversation's memory is Claude Code's own, kept per project folder. The board does not copy it. It records the
session's `folder` (D1), shows it on the session chip, and the fork command (D4) runs in that folder, so the new
conversation finds the same memory. A session in a subfolder of the board's folder finds the board by itself (0.26.2);
one in another folder, such as a sibling worktree, keeps using `join`.

### D7. A conversation that runs `/board` with no name

Today it takes the home name. When another conversation holds that name, its waiter is refused and exits with code 3
after 15 s, and any card it wrote meanwhile with no owner became the home session's.

- **A. Ask at once when the home name is held.** A free home name is taken as today. A held one makes the skill ask the
  person for a name, offering the conversation's display name; no silent home claim, no 15 s wait.
- B. Every conversation must give a name, the first one included.
- C. Name it automatically from its display name or a short id, without asking.

### D8. A busy session and new replies (ruled: C, 2026-12-16)

Today a session has no waiter while it works on a turn: the waiter ended when it woke the conversation and starts
again at the turn's end. Replies on its cards are stored at once but reach it together when the turn ends. The page
marks a busy session (a running card or a reply not closed, `isBusy`) "not listening" only after ten minutes;
before that only the home session's header chip says "running".

- A. Show the queue: the page marks a waiting reply "queued: <session> is busy on <card> since <time>", and every
  session's chip says busy, from `isBusy`. Delivery stays at the turn's end.
- B. A, and listen during the turn: the skill starts the waiter again right after reading a reply, before the work,
  so a new reply can reach the conversation mid-turn. Depends on Claude Code delivering a background notice
  mid-turn; not verified, so the first build step tests it.
- **C. Selected: B, and hand long work to a sub-agent.** The session keeps its own turns short and gives work longer
  than a few minutes to an agent it starts, so it stays free to answer. The card shows the agent's work as running,
  and the session reports when the agent is done. Cost: agents and their tokens.
- D. Keep it as it is.

### D9. A conversation without the plugin's hook (ruled: detect it, 2026-12-16)

The plugin's Stop hook sends each turn's terminal text to the board (`POST /api/turn`); the page shows it under "Full
text". Claude Code registers a plugin's hooks when it starts a conversation's process, so a conversation started
before the hook shipped (0.23.0) has none until it is restarted, even after `/board` loads the new skill. The hook is
silent by design, so nothing shows the gap. Seen on 2026-12-16: the `testing` conversation (a8c6056c, started under
0.9.0) wrote 47 talk lines and had 0 turns kept; `/hooks` there listed nothing until a restart.

Selected: the server detects it and the board says so.

- The server notes, per Claude id, when a waiter connects and when a `POST /api/turn` arrives (kept or not).
- When a waiter connects for a conversation that wrote stamped talk lines before its previous waiter connected, and
  no turn has arrived from it since that previous connect, the session gets `noHook: true`. The check runs one turn
  late on purpose: the waiter starts inside a turn, before that turn's Stop hook runs. A turn arriving clears it.
- The page shows on the session's chip and tab, where the "not listening" mark goes: "no river-board hook: restart
  this conversation (`claude --resume <id>`)". The waiter prints the same line when it starts, so the conversation tells the person,
  and `board.py check` lists it.
- The board cannot load the hook itself; only a restart does.

### D10. Reconnecting after a restart (ruled: A, 2026-12-16)

The waiter is a background shell task of the conversation. A restart of VS Code or the terminal ends Claude Code's
process and its tasks with it (the waiter's output ends `[killed]`; Claude Code reports it as "didn't finish before
the previous session ended"). The skill starts the waiter only at the end of a turn, and a resumed conversation takes
no turn until the person writes to it, so its cards go unheard until then. The page says "away" only for the home
session's waiter; another session's card says "reads replies at its next turn".

Selected:

- A `SessionStart` hook for `resume` (the plugin's second hook): in a folder with a board, it adds a line to the
  conversation's context naming its board session and telling it to start its waiter first thing at its next turn,
  whatever the message, and to read what waited. Not verified: whether a `SessionStart` hook can make a conversation
  act with no message. It is expected to add context only, so one message is still needed.
- The page already marks each session "not listening" on its chips and tab (0.26.2). D10 adds the time and the
  remedy to that mark: "not listening since <time>: send that conversation any message", from `lastSeen` (D1).
- A conversation whose tab was closed must not rejoin by itself: the hook's line tells it to start the waiter only
  when the board still has open cards it owns. The server's end mark lasts ten minutes, so it cannot be relied on.

Design only until D1-D7 are ruled.

### D11. How a conversation finds its board (binding)

Today a command finds the board from the folder its shell is in (0.26.2: that folder or its nearest parent with a
pointer), and a folder outside needs a `join` pointer of its own. A conversation's shell moves between the repos and
worktrees it works on, so the board it reaches changes with it (the 12-17 case). Both the shell and the hooks know
the conversation's id: `CLAUDE_CODE_SESSION_ID` in every shell command (the waiter already sends it), `session_id`
in every hook's input.

- **A. Bind by conversation id.** When a waiter connects, the server writes the binding to the machine registry,
  `<instance>/sessions/<claude id>.json` (the instance folder, D18: `~/.claude/river-board/live/` for the live
  board): board folder, session name, first and last seen (D12). Every
  `board.py` command and both hooks look up their conversation's id there first, and use the current folder only
  for a conversation with no binding (its first `/board`). A bound conversation reaches its board from any folder
  or worktree, with no pointer files outside the board's folder and no `--project`.
  - When the current folder has a board other than the bound one, the bound one wins and the command prints one
    line naming both, so a deliberate switch is a `/board` in the other folder, which binds there.
  - Joining a session to another project's board: run `/board` in that board's folder (or `board.py bind
    <folder> --session <name>` from anywhere); the binding moves, and its cards stay with their board.
  - Joining a whole project to another board stays `board.py join` (a pointer), for folders whose new
    conversations should land on that board by default.
  - Closing a session's tab or `board.py leave` removes the binding.
- B. Keep the folder rule (0.26.2). A conversation that works in a worktree starts its waiter from the board's folder
  or passes `--project` (as `llm-evalutors` now does), and the skill says so. A slip fails loudly with "No board
  here or in a parent folder", no longer silently.
- C. A `join` pointer in every worktree a session uses. One file per effort folder, each naming one session, left
  behind when the worktree goes. Not recommended.

### D12. The machine registry (ledger)

`~/.claude/river-board/boards/` exists today: one entry per board, written at every server start. It holds folders
and titles, nothing about sessions.

- **A. Two small indexes, no board content.** `boards/` as today, and `sessions/` for the bindings (D11): one file per
  conversation id with board folder, session name, conversation folder, plugin version, first and last seen. Cards,
  topics, items and talk stay only in each board's `.claude/board/data/`. The per-board `sessions` collection (D1)
  keeps what the page shows (title, held, `noHook`); the registry keeps only where a conversation belongs. The server
  writes both when a waiter connects. `board.py boards` gains each board's sessions and whether they listen.
- B. A full ledger: the registry also copies every board's cards and topics, for one cross-board view without a
  server. Two copies to keep in step, apart after any crash between the two writes.
- C. No new registry; D1's per-board record only. A conversation outside the board's folder still cannot find its
  board.

### D13. One server per board, or one for the machine

- **A. One server per board, as today.** Each board keeps its own folder, port, token and version replacement, so
  boards are isolated without extra rules. Joining across boards is a binding (D11) or a `join` pointer, and the
  registry (D12) gives the list of all boards and sessions.
- B. One server for the machine, serving every board under `/b/<board>/`. One port and one version, and a card could
  move between boards inside one process. Costs: new paths, page addresses and tokens per board; a crash or a version
  replacement stops every board at once.

None of the six cases above came from the number of servers: they came from binding by folder, old code in running
conversations, and lost waiters. B fixes none of these, so A, unless boards must share cards.

### D14. Plugin updates and running conversations

`claude plugin update` installs a new version folder and says "Restart to apply changes" (seen on 12-17: 0.24.1 to
0.26.2, both folders kept). A running conversation keeps its old folder for `board.py` (the skill names it) and for
its hooks (`${CLAUDE_PLUGIN_ROOT}`), until a restart or `/reload-plugins`. The board cannot restart or reload a
conversation, and Claude Code offers no way for another process to do it. A conversation does not keep `board.py`
loaded: every command, waiter and hook run is a new process, so what a run executes can change between two runs.

- **A. river-board keeps its own record of its code, and every run starts from one launcher.**
  - Record: `<instance>/code.json`, the version and folder of the newest river-board code seen on this
    machine, and the versions seen before. river-board writes it itself and never reads Claude Code's files for it:
    every `board.py`, hook and server run checks it at start and writes itself when its own version is newer or the
    recorded folder is gone. Claude Code gives a plugin no install or update hook (none in `claude plugin --help`,
    none in any installed plugin's hooks), so the record learns of a new version at its first run: a new
    conversation's `SessionStart` hook (D10), any command from a conversation that loaded it, or `board.py install`,
    which the person runs once after `claude plugin update` (the README's update note says so).
  - Development: `board.py install --from <clone>` records a clone as the code, as this board runs from the fork's
    clone today; `board.py install` from an installed version goes back to it.
  - Launcher: `<instance>/bin/board.py`, a few lines that read the record and run that version's
    `board.py` with the same arguments. Every run writes or refreshes it. The skill says: run the launcher when it
    exists, else `<this skill's folder>/board.py`. It lives outside the plugin cache, so it does not depend on Claude
    Code keeping old version folders.
  - Hooks: `hooks.json` has to name `${CLAUDE_PLUGIN_ROOT}`; the hook file there reads the record and hands over to
    the newest `board_hooks.py`. A record that cannot be read: the run uses its own version, as today.
  - Skill text: a conversation keeps the `SKILL.md` it read. Each command passes the version its skill came from;
    when the launcher runs a newer one it prints "river-board 0.26.2 → 0.27.0: read <folder>/SKILL.md before going
    on", and the skill tells Claude to do that.
  - Every hand-over prints both versions on stderr; `check` and `board.py servers` (D16) show the version in use.
  - Rolling back: `board.py install --from <older folder>` points the record back; every conversation follows at its
    next command.
  - Only a new kind of hook (D10's `SessionStart`) needs a restart. The Stop hook sends the version it was
    registered from; the chip marks a session whose hooks are too old, with `claude --resume <id>`.
  - Conversations on a version from before D14 need one last restart.
- B. Read Claude Code's `~/.claude/plugins/installed_plugins.json` (`installPath`) instead of an own record. No
  install step, but tied to an internal file whose format may change, and to the cache's old folders staying.
- C. Refuse older clients (409, "run /reload-plugins"). Forces the update, but stops a conversation mid-work, and a
  reload has ended a waiter before.
- D. Warn only: the waiter and `check` print "board.py 0.24.1 is older than the server's 0.26.2: run
  /reload-plugins, then /board".

### D15. A waiter that listens to the wrong board

Today the page marks the session "not listening", but the conversation believes it waits and says nothing.

- **A. The waiter names its board, and only "Open a board" makes one.** Its first line: "Listening on
  indigo-platform (/Users/…/indigo-platform) as llm-evalutors, 3 open cards". A conversation reads a waiter's
  output only when it ends, so a waiter whose board has no cards at all ends at once (a new exit code) with "this
  board has no cards: is it the right one?", and the conversation hears it in the same turn instead of waiting on
  nothing. The board's home session, which just opened it, is exempt. No command but opening a board writes a
  `board.json` or starts a server in a folder without one (0.26.2 holds this; A keeps it as a rule with a test).
- B. As 0.26.2: the refusal without a board, nothing more.

### D16. Several boards at once: the live board and test boards

Upgrading river-board itself needs one or more test boards running code under test beside the live board, as W9's
test rule does today with `RIVER_BOARD_HOME=<scratch>/rb-home`. Today `board.py boards` lists boards with running yes
or no, and nothing upgrades or stops them together.

- **A. Each test board belongs to its own instance (D18)**, with its own code record, servers and bindings, so code
  under test never reaches a live conversation and live code never runs a test.
  - Each board's registry entry (`boards/`, D12) gains port, pid, version, state (running or stopped when idle) and
    last start. No token: it stays in the board's folder.
  - `board.py servers` lists the instance's boards: server state, version, sessions bound and listening.
    `--upgrade` replaces every running server older than the instance's code record (D14); `--stop <board>` stops
    one. `board.py instances` lists the instances and their code versions.
  - No links between boards, and no card is copied.
- B. Test boards in the live instance, told apart by folder. One code record for both: a test runs the live code, or
  a test install switches every live conversation to code under test. Not recommended.
- C. As today: `board.py boards` only, and `RIVER_BOARD_HOME` by hand.

### D17. Where a board lives

- **A. Only in a project folder the person picks** (here `indigo-platform`), never in a worktree or an effort folder.
  A conversation that works in worktrees stays bound to the project's board (D11); its effort is a card there, with
  topic cards under it (D5). Test boards live in scratch project folders of their own instance. A project folder
  belongs to one instance: its `board.json` records the instance, and a run from another instance refuses, so two
  servers never share one `.claude/board/server.json`.
- B. A board per effort under the project folder, `<project>/.claude/boards/<slug>/`. Not needed once binding exists.
- C. A board in the effort folder. It blocks `effort_workspace.sh remove`, which refuses ("BLOCKED") while the effort
  folder holds anything but worktrees and links, and goes with it.

### D18. Instances: the live board and test boards

Today the machine has one bookkeeping folder, `~/.claude/river-board/` (only `boards/`), which `RIVER_BOARD_HOME`
replaces (`board_server.py` `registry_dir`); the tests set it (`tests/test_board.py`).

- **A. Named instances.**
  - An instance is the folder `${RIVER_BOARD_HOME:-~/.claude/river-board}/${RIVER_BOARD_NAME:-live}/`. It holds the
    instance's `code.json`, `bin/board.py`, `boards/` and `sessions/`. The live instance is
    `~/.claude/river-board/live/`. Every registry path in D11-D17 is inside the instance folder.
  - A conversation picks its instance once, when it joins; then its binding decides (D11). Commands and hooks find
    the binding by the conversation id in `<home>/*/sessions/<id>.json`, so the instance needs no variable in the
    conversation's environment, and the Stop hook, which sees only that environment, follows the binding too. A
    conversation is bound in one instance at a time: binding in another removes the old binding.
  - `RIVER_BOARD_HOME` is needed only for an instance outside the default home, set when the conversation starts.
    `RIVER_BOARD_NAME` set at start makes that instance the conversation's default for its first join.
  - How the person names the instance when joining (ruled: a, 2026-12-17):
    - **a. An argument of today's command: `/river-board:board instance w9-test`** (`board.py --instance w9-test`).
      No new files, works at once, nothing to restart. Chosen by the person (2026-12-17).
    - b. `board.py instance new w9-test` writes a personal skill `~/.claude/skills/w9-test-board/`, giving
      `/w9-test-board`. Outside the `river-board:` names; whether a skill added mid-conversation is seen without a
      restart is not verified.
    - c. `/river-board:w9-test-board`: a skill folder written into the plugin's installed folder, which belongs to
      Claude Code and is replaced at every update. Not recommended.
  - Code under test: the instance's `code.json` points at the worktree (`board.py --instance w9-test install --from
    <worktree>`). The installed plugin's hook files hand over to it (D14), and the waiter prints "read
    <worktree>/plugins/river-board/skills/board/SKILL.md", so a test conversation needs no `--plugin-dir`.
  - Telling them apart: the waiter's first line names the instance; the page header shows a badge for any instance
    but `live`; Explain's child process receives `RIVER_BOARD_NAME` (`board_explain.py` passes only listed
    `RIVER_BOARD_*` variables).
  - Change to today: `RIVER_BOARD_HOME` becomes the home of instances rather than the bookkeeping folder itself.
    Today's `~/.claude/river-board/boards/` moves once into `live/boards/`; the tests set both variables.
- B. `RIVER_BOARD_HOME` only, no names, as today: each test instance needs a full path in the conversation's
  environment, and the hooks follow only that environment.
- C. One instance: test boards share the live bookkeeping (D16 B's problems).

### Costs of the recommended options, and how each is limited

| Cost | From | Limited by | Decision |
|---|---|---|---|
| New code runs under old skill text | the hand-over | a one-line notice to re-read `SKILL.md`, and the skill's rule to do so | D14 |
| Which code runs is not the path you see | the launcher | both versions printed on every hand-over; `check` and `servers` show the version in use | D14, D16 |
| A new version is unknown until something of it runs | no install hook in Claude Code | a new conversation's `SessionStart` hook; `board.py install` after an update | D14 |
| Claude Code changes its plugin files or prunes old version folders | - | river-board's own record; the launcher outside the cache | D14 |
| A bad release reaches every conversation at once | the launcher | `board.py install --from <older folder>` rolls all back at their next command | D14 |
| Empty-board exit on a board just opened | D15 | the home session is exempt | D15 |
| Bindings outlive their conversations | D11 | removed on tab close and `leave`; expiry is open question 2 | D11 |
| More servers running | D16 | each ends after 30 minutes idle, as today; `servers --stop` | D16 |
| Every run looks for its conversation's binding across instances | D18 | a few small files in one folder; a conversation is bound in one instance at a time | D18 |
| `RIVER_BOARD_HOME` changes meaning | D18 | a one-time move of `boards/` into `live/`; the tests set both variables | D18 |
| A test conversation must name its instance once | D18 | `/river-board:board instance <name>`, or `RIVER_BOARD_NAME` at start; the waiter's first line and the page badge show it | D18 |

## Worked example

The case above, under D1–D5 A:

1. The page shows one chip "river-board-mgmt, genai-ingest: same conversation (Instrumentation framework support
   worktree)" on W8 and W9. The person sees the mix-up at once.
2. They press "Fork into a new session" on W9. The page shows
   `claude --resume d159aa24-... --fork-session -n river-board-mgmt` and the first message.
3. They run it in a terminal and paste the message. The new conversation starts `wait --session river-board-mgmt`.
   The board records the new Claude id for that name, and W8 and W9 now wake it, not the old conversation.
4. On W9 they open a topic "Pin rendering", card W9.1 (`parent` W9, `sub` 1), and later raise it to its own card.

## Build and test

- Work in a separate worktree of the clone; the live board runs from the clone's checked-out branch.
- Each decision lands as its own pull request: D1+D2+D7 (data, chip, naming), D3 (move), D4+D6 (fork command, folder),
  D5 (the parent's topic list, the back line, Raise to a card; the fields exist), D8 (queue, listening during a turn,
  hand-off to agents; starts with the mid-turn delivery test), D9 (missing-hook detection), D10 (resume hook, time and
  remedy on the "not listening" mark), D11+D12+D15 (registry `sessions/`, binding lookup in `board.py` and the hooks,
  `bind`/`leave`, the waiter's first line and empty-board exit), D14 (code record, launcher, `install`, skill notice,
  hook version mark), D18 (instance folders, `--instance`, the binding lookup across instances, the one-time move),
  D16+D17 (`servers`, `instances`, one instance per project folder).
- Order: D14+D18 first (the code record lives in the instance folder), so every later change reaches running
  conversations without a restart; then D11+D12+D15, then D16+D17, then D1+D2+D7. River-board's own upgrades are
  then tested in a test instance beside the live board. A conversation on a version before D14 needs one last restart.
- D11 is tested with a conversation that `cd`s into a sibling worktree between its write and its `wait`, the 12-17
  case, and must still reach its board.
- Each comes with server and page tests in `tests/test_board.py`, run under node as the page tests are, and a check
  on a throwaway board in a scratch folder with two Claude conversations.
- The skill (`SKILL.md`) changes in the same pull request as the behaviour it describes.

## Open questions

1. Should a card's move wake the *old* owner too, so it stops acting on the card mid-turn?
2. Should `sessions` documents and registry bindings (D11) expire when a conversation has not connected for a long
   time, or stay as history?
3. Does Roy want this upstream, or as a fork-only feature?
4. Does `/reload-plugins` always end a conversation's background tasks, or was the 12-16 case a one-off? Seen once,
   not reproduced.
5. Does a `SessionStart` hook receive `source: resume` and the session id, as Claude Code's documentation says? Not
   tested here; D10 depends on it. The Stop hook's `session_id`, which D11 uses, is read by today's hook.
6. Does Claude Code prune old plugin version folders from its cache? It kept 0.24.1 after the update on 12-17. D14's
   launcher does not depend on it.
7. Claude Code has no install or update hook for plugins: checked in `claude plugin --help` and the installed plugins'
   hooks only. If one appears, D14's record can be written at install too.
