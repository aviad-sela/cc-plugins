# Session-aware river board

Status: design for discussion. Nothing of it is built. Checked against river-board 0.33.0 (Roy's main, 969d663):
Roy's releases up to 0.31.0 of 12-17, our fixes 0.31.1 to 0.32.1 of 12-18, and Roy's 0.33.0 of 12-20. Part 1 names
0.32.1 where it describes behaviour; 0.33.0 leaves that behaviour as it was for Claude Code (section 1.5). The design began on 0.26.5; section 1.5
lists what changed since and what it means for each decision, and `research/roy-0.27.2-to-0.31.0.md` gives the code
evidence. Review round 1 (`review/design-review-1.md`) and the wave consultation (`review/consult-waves.md`) are
folded in; the consultation's run on throwaway boards was repeated by the design session on 2026-12-17 with the same
results.

How to read it: Part 1 is the board as it works today, the two ways a command misses its board, and what Roy's
releases since 0.26.5 changed for this design. Part 2 is the
target: its concepts, how they relate, and how robust it is to changes in Claude Code. Part 3 is the waves: small pull
requests, each later one brought in by an incident it fixes. Part 4 lists every decision. Each decision starts from
a situation that happened or can happen, then the options with their cost, the recommendation, and Roy's position.

What you rule on now, for wave 1: D15 (a waiter on a board that is not its conversation's), D11 (no board found),
D1 (keep `claude_ids.json`; where the record shows), D19 (what the skill does when a waiter refuses) and D20 (which
incident the wave 1 test reproduces). One question goes to Roy first: did his subfolder hold a pointer?

# Part 1. Today (river-board 0.32.1)

## 1.1 The concepts today

| Concept | What it is | Identity | Made by | Lives in | Ends when |
|---|---|---|---|---|---|
| Project folder | A folder that holds a board's pointer | its path | the person, when they open a board there | the disk | the person deletes the pointer |
| Pointer | `.claude/board.json`: `mode` (`local` or `joined`), title, home session name | the file | the conversation, by hand, at "Open a board" (no `board.py` command writes it) | the project folder | deleted by hand |
| Board | The data: one file per document, `.claude/board/data/<collection>/<id>.json` | its project folder | the server, at the first write | the project folder | the folder goes |
| Server | `board_server.py`: serves the page, the only writer, sends one event stream | port, pid and token in `.claude/board/server.json`; `server.lock` keeps it to one | any `board.py` command, when none answers | a process | 30 minutes with no page and no waiter; replaced by a newer `board.py` |
| Registry | `~/.claude/river-board/boards/<hash>.json`: folder, title, home session, start time | a hash of the folder | the server, at every start | `~/.claude/river-board/` (or `$RIVER_BOARD_HOME`) | `board.py boards` drops an entry whose folder has no board |
| Page | `board.html` in a browser | the server's address | the person | the browser | closed |
| Session | A name that owns cards; the pointer's name is the home session | the name | the person ("work on the board as X"), or the home name | `owner` on cards; `claude_ids.json` keeps name to last conversation id | its tab is closed: its open cards are archived |
| Team | A hub (`river_hub.py`, on a shared machine) carries notes between boards; a member is one board (0.31.0) | the member id, in `.claude/board/team.json` | `board.py team join <link>` | the hub and each board | the member leaves |
| Conversation | One Claude Code conversation | `CLAUDE_CODE_SESSION_ID`, the same id the hooks get | the person | Claude Code | closed; `/clear` and a fork give a new id |
| Waiter | `board.py wait --session <name>`, a background task of the conversation | the name: a second waiter for a name is refused while the first is connected (exit 3) | the conversation, at the end of each turn | a process | at every wake; with the conversation (exit 2); when its tab is closed (exit 4) |
| Card | A work stream, `owner` = a session name, numbered `W<n>`. A teammate's note arrives as an incoming card that belongs to no session until the person takes it (0.31.0); the morning digest card is run by the server (0.30.0) | `W<n>` | a session, the person, the server or the hub | the board | archived |
| Sub-card | A card with `parent` and `sub`, numbered `W<n>.<k>`: a recurring card's result, a spin-off (0.27.0), or a card moved under another. Shown as chips on its parent (0.28.0) and right after it in the list (0.31.1) | `W<n>.<k>`; `formerNo` keeps its label before a move | `new-card --parent`; Move under and `move-under` (0.31.0); ← and → on the grip and `move-out` (0.32.0) | the board | archived |
| Item | An ask, a decision, a note or a reply on a card | its id | a session or the person | the board | closed |
| Topic | One problem put to the person for a ruling: one decision item (`topics.md`, 0.26.4) | the item | a session | the board | the item is closed |
| Hooks | `SessionStart`: sets up or refreshes the session meters (0.27.0). `Stop`: sends a turn's text to the board | - | Claude Code, from `hooks.json`, when the conversation's process starts | Claude Code | the process ends; `/reload-plugins` reloads them |
| Adapter | `agent.py` and `agent_claude.py` (0.30.0): the one place that reads Claude Code: the conversation id, hook input, the plugins folder | - | the plugin | the plugin code | - |
| Plugin code | `board.py`, server, page, hooks, skill | its version | `claude plugin install`; Claude Code's auto-update (0.26.5) | the plugin cache, one folder per version (or the clone, for a folder marketplace) | an old folder is removed 14 days after an update unless in use |

## 1.2 How the pieces work together

<!-- FIG:today -->

How a command finds its board and its code today:

1. **Board:** the folder the command runs in, or its nearest parent with a pointer (0.26.2), the way git finds a
   repository. A `joined` pointer sends it on to another folder's board. With none it refuses and writes nothing.
   The Stop hook takes its start folder as it is, with no upward search.
2. **Code:** the skill names `<this skill's folder>/board.py`, the folder of the version the conversation loaded.
   Both hooks run from the version the process registered. Every read of Claude Code goes through the adapter.
3. **Server version:** a `board.py` newer than the running server replaces it. An older one works against a newer
   server and says nothing. A waiter whose server ended starts it again from its own folder, at its own version.
4. **New version:** auto-update puts it on disk (0.26.5). The header's update dot (0.29.0) names the step: reload
   this page (the server is newer than the page), type `/reload-plugins` in your sessions (Claude Code installed a
   newer version than the server runs), or update (the marketplace publishes a newer one). Each running conversation
   stays on its old code until the person types `/reload-plugins`.

How a card and a conversation talk: the person replies on the page; the server stores it at once; the session's
waiter wakes and ends, which tells the conversation; the conversation reads the reply, acts, writes back through
`board.py`, and starts its waiter again at the end of its turn. A busy conversation has no waiter until its turn
ends.

<!-- FIG:messages -->

## 1.3 Two ways a command misses its board

Every lost connection on the board side comes down to one of two cases. Each was run on throwaway boards with the
0.26.5 code (`review/consult-waves.md`, cases S and W; repeated by the design session).

<!-- FIG:classes -->

| Case | What the command finds | What 0.32.1 does (as since 0.26.2) | Who is told |
|---|---|---|---|
| S: no pointer | Nothing in the folder or above it: the shell is in a sibling worktree, as on 12-17 | Exit 1, "No board here or in a parent folder", nothing written | The conversation, if it reads the error. The skill's rule "any other error: start it again" restarts it in the same folder |
| W: wrong pointer | A pointer nearer than the conversation's board: a board in a subfolder, a pointer copied into a worktree by git, a board in a workspace root | The waiter connects to that board, prints nothing and keeps running; the right board shows nobody listening; both boards now hold the conversation's id | Nobody. Replies on the right board wait unread |

0.26.2 made case S loud: before it, a waiter took the current folder as its project and made an empty board there,
which is the 12-17 case. Case W is the one that still loses replies without anyone being told.

## 1.4 What went wrong, 16 and 17 December

Seven times a session stopped hearing its cards, or never started. Each was found only when the person asked the
conversation why it did not answer.

| When (UTC) | What happened | Cause | Case |
|---|---|---|---|
| 12-16 13:32 | The start message for `river-board-mgmt` went into the wrong conversation (d159aa24), which then held two names | A name belongs to whichever conversation starts its waiter, and nothing shows which | name |
| 12-16 | The `testing` conversation (a8c6056c) wrote 47 talk lines and 0 turns reached the board | Its process started under 0.9.0; hooks are registered at process start | hook |
| 12-16 | `/reload-plugins` in `river-board-mgmt` ended its waiter | The waiter is a background task; a second `/reload-plugins` on 12-17 did not end it | waiter lost |
| 12-16 | A VS Code restart ended every waiter; `river-board-mgmt` stayed deaf until asked | A resumed conversation starts its waiter only at its next turn | waiter lost |
| 12-16 16:09 | A board server started in `indigo-worktrees/os-prep-references/indigo-plugin-base` | As 12-17, as far as the registry shows | S (old code) |
| 12-17 09:50 | `llm-evalutors` listened for 51 minutes to an empty board it had just made; its T2 and T7 replies went unread | Below | S (old code) |
| 12-16 (Roy) | Roy's session waited on a board in a subfolder; its replies were lost | Not known: either old code made a board there (S, fixed by 0.26.2) or the subfolder held a pointer (W, open) | S or W |

The 12-17 case, from that conversation's transcript (b2bb8234) and the processes:

1. 09:50:43: it wrote to its card with `cd /Users/sela/workspace/git/ops/indigo-platform; python3 <cache>/0.24.1/.../board.py ...`. Right board.
2. 09:50:47: Claude Code put its shell back in its last folder, `indigo-worktrees/evaluator-try/indigo-core/packages/evaluation/src/indigo/evaluation`.
3. 09:50:56: it started `board.py wait --session llm-evalutors` from the 0.24.1 cache with no `cd`.
4. 0.24.1 took the current folder as the project, started a new server there (port 49588) and wrote an empty board.
   0.26.5 and later refuse instead (case S); `indigo-worktrees` is not under `indigo-platform`, so it would still not reach
   the board.
5. The real board had no waiter for `llm-evalutors`: the page marked it "not listening", the conversation believed
   it was listening.
6. 10:41:50: the person asked "did you receive W12 latest asks?".

What the cases share: a conversation finds its board by the folder its shell happens to be in, finds its code by
the folder its skill was loaded from, and listens through a background task its own process can lose. All three
drift, and nothing tells the conversation.

## 1.5 What changed since the design began (0.26.5 to 0.33.0)

Roy released 0.27.0 to 0.31.0 on 12-17; our fixes 0.31.1 to 0.32.1 followed on 12-18; Roy released 0.33.0 on 12-20.
None of them changes how a
command finds its board (`find_project`, `board_project`), the waiter, or `claude_ids.json`, so neither case of 1.3 and
none of the incidents of 1.4 is fixed by them. They change where wave 1's code goes and shrink some later decisions.

| Version | What it brought | What it means here |
|---|---|---|
| 0.27.0 | A `SessionStart` hook (meters setup); spin-off cards numbered under their card | D10's resume line goes into this hook entry, not a new hook |
| 0.28.0 | Sub-cards as chips on their parent; a turn's full text in place | D5's basic form is built |
| 0.29.0 | The update dot with What's new; the CHANGELOG | D14's "tell the person" half is built; D23's case is now shown, not prevented |
| 0.30.0 | One adapter for Claude Code (`agent.py`, `agent_claude.py`); the morning digest card | Wave 1 reads the conversation id through the adapter; D21 and D22 change one seam (`board_folder_of`) and read hook input through it |
| 0.31.0 | Team boards and a hub; teammates' notes as incoming cards; Move under | A card now has one of three owners: a session, nobody (incoming), or the home session after a take; the record and the wave 1 marks leave incoming cards out, as `owns()` does. Move under changes a card's number, not its owner, so D3's action is named "Move to session" |
| 0.31.1 to 0.32.1 (ours) | A family stays together in the list; `move-out`; ← and → on the grip; a card returning under its old parent gets its old label back | D5 shrinks to sub-cards owned by another session than their parent |
| 0.33.0 | A Codex CLI adapter that hands replies to its session through hooks (start, prompt, end of turn), no waiter; a second `SessionStart` entry, `board_hooks.py start`, that tells the server each conversation id it sees, kept in `hooks_seen.json` (start, prompt, stop times, the last 50); `board.py doctor` and the Connection check per session; `board.py init`; the claude.ai copy as page data; phone push | D1's record has a second source, by conversation id: when each was last seen. D10's resume line goes into `start()` of `board_hooks.py`, which already returns the board status and waiting replies to a Codex session; whether that text makes a resumed Claude Code conversation act before a message is still the open test. `doctor` reports a session's hooks and waiter but lists no resume command |

# Part 2. The target design

## 2.1 Goals

1. A conversation never silently loses its board: it reaches it from any folder, or is told plainly that it did not.
2. Anyone can see which conversation a session name belongs to.
3. A new river-board version reaches running conversations without a restart where Claude Code allows it.
4. River-board's own upgrades can be tested beside the live board without touching it.

Not a goal: the board starting, restarting or reloading a conversation. Claude Code offers no way for another
process to do that.

## 2.2 The concepts and how they relate

```
person
 └── board            one per project folder the person picks (pointer + .claude/board/)
      ├── server      one per board, started on demand, replaced by newer code
      ├── session     a name; its record says which conversation holds it            (wave 1)
      │    └── card   owner = the session name (an incoming team note: none until taken)
      │         ├── item       asks, decisions, notes; a topic put to the person = one decision item
      │         └── sub-card   W<n>.<k>: a result, a spin-off or a moved card, shown under its card
      └── page

conversation (Claude Code id) ── holds ──> one session name on one board
                              ── finds ──> its board by the folder; the record refuses a wrong one (wave 1)
                                           and answers when no folder has one (wave 1 or 2)
registry (~/.claude/river-board/boards/) ── lists the boards; read to find the records
team hub (0.31.0)  ── carries notes between boards; this design does not change it

later, each with its incident: instances for test boards, a code record and launcher, a sessions registry
```

| Concept | Identity | Made by | Ends when | Changes from today |
|---|---|---|---|---|
| Session record | the name, on its board | the server, when a waiter connects | the tab is closed (`closedAt`, wave 2) | new (wave 1); `claude_ids.json` stays beside it |
| Board lookup | - | `board.py`, before a waiter connects | - | the record can stop a waiter (wave 1) and answer when no pointer is found |
| Card, item, sub-card | as today | as today | as today | a card moved to another session wakes its new owner (wave 2) |

Relations that hold everywhere:

- The folder decides which board a command reaches. The record never sends a command to another board while a
  folder has one; it can only stop a waiter and say which board is this conversation's.
- A session name is held by one conversation at a time; a new holder is shown on the page.
- A topic is an item; a sub-card is a card. Neither replaces the other.

## 2.3 Lifecycle, end to end

| Stage | Today (0.32.1) | Target | Wave |
|---|---|---|---|
| 1. Open a board | The conversation writes the pointer by hand | `board.py open` writes it and refuses a folder that has one | later |
| 2. Server | One per board, started by any command, replaced by a newer one | A waiter restarts the installed version's server, not its own | 2 |
| 3. A conversation joins | The waiter connects; `claude_ids.json` is written | The server also writes the session record and shows it | 1 |
| 4. A waiter finds the board | The nearest pointer up from the shell's folder | The same; refused when the conversation is recorded on another board and never on this one; with no pointer, the one board it is recorded on | 1 |
| 5. Listening | A background waiter per turn | Its first line names the board, the name and since when it listens there | 1 |
| 6. Turns | The Stop hook posts from its start folder only | The Stop hook finds the board through the record; it checks a waiter runs | 2 |
| 7. A new version | Auto-update; the update dot; `/reload-plugins` per conversation | As today; a launcher only with its incident | later |
| 8. Restart or resume | Waiters die with the process; deaf until a message. A `SessionStart` hook runs, for the meters only | The Stop hook check (wave 2); a resume line in the existing `SessionStart` hook, after a test | 2 |
| 9. Cards between sessions | A plain `owner` write (Move under changes the number, not the owner) | Closing a tab offers to move its cards to another session | 2 |
| 10. Leave or end | Closing a tab archives the cards; the end mark lives 600 s in memory | `closedAt` on the record; `/clear` marks the session ended | 2, later |

## 2.4 Folder pointer or conversation id

Both stay. Three forms were weighed for how a command uses them.

| Form | What decides the board | Case S (no pointer) | Case W (wrong pointer) | Risk |
|---|---|---|---|---|
| a. Folder only (today) | the nearest pointer | refused | silent | as today |
| b. Folder decides, record checks (recommended) | the nearest pointer; the record can stop a waiter, and answers when no pointer is found | reaches the one recorded board, one printed line | the waiter ends at once and names both boards | one refusal the first time a conversation starts a waiter on a second board |
| c. Id first (binding) | the conversation's binding, then the folder | reaches the bound board | reaches the bound board | every command can go to a board other than the folder's, without a word |

Scenarios where they differ (from `review/consult-waves.md` A.3):

| Scenario | a. Folder only | b. Folder decides, record checks | c. Id first |
|---|---|---|---|
| 12-17: shell in a sibling worktree, no pointer | "No board here" | reaches the board | reaches the board |
| A pointer copied into a worktree by git, or a board in a workspace root | wrong board, silent | the waiter ends and names both boards | right board |
| A test of a river-board change on a scratch board, `RIVER_BOARD_HOME` forgotten | scratch board: right | scratch board, one note | the live board: wrong, and silent |
| A deliberate move to another project's board | `cd` there, `/board` | refused once, with the command to use | the binding must be moved first |
| A conversation's very first waiter lands on a wrong board | silent | silent: no record yet | silent: the first join uses the folder |
| `/clear`, a fork | folder rule | folder rule (new id, no record) | folder rule (new id, not bound) |

Reading: b fixes the same incidents as c, without sending a command anywhere the folder did not point. A refusal
cannot write to a wrong board; it hands the choice to the conversation with both commands. Ending the waiter is also
the only signal that reaches a conversation from a background task without it asking: a running waiter's output is
not delivered until the task ends or is read. Binding first stays in "later", and needs a redesign before it is built:
a scratch board has to refuse or ask, not redirect.

## 2.5 New versions: today and the next step

0.26.5 solved **delivery**: one install command, and auto-update puts a new version on disk. 0.29.0's update dot
tells the person which step is due. **Activation** stays with the person: each running conversation keeps its old
`board.py` and hooks until `/reload-plugins` or a restart.

| Question | Today (0.32.1) | Target |
|---|---|---|
| How a new version gets on disk | Claude Code auto-update | The same |
| How a running conversation starts using it | `/reload-plugins` in each conversation | The same; a launcher later, with its incident |
| Which version runs the server | The newest `board.py` that ran a command, or the waiter's own after a crash; the update dot shows when the installed version is newer | The installed version, also when a waiter restarts it (wave 2, D23) |
| A development clone | A folder marketplace is re-read from the clone by `/reload-plugins`; `claude plugin update` says "nothing to update" (seen 12-17 and 12-18) | Later: a pin (D14) |

## 2.6 Robustness to changes in Claude Code

| Claude Code feature | Documented | Used today | Used by the target | If it changes | Fallback |
|---|---|---|---|---|---|
| `CLAUDE_CODE_SESSION_ID` in shell commands | Yes; new on `/clear` and a fork | Talk lines, waiter, meters, read through the adapter | Session record, the check and the lookup (wave 1), through the adapter | No record is written | The folder rule, as today |
| The adapter (`agent_claude.py`, 0.30.0) | ours | Every read of Claude Code | The same; each new read goes there | One file to change | - |
| `session_id`, `source`, `background_tasks` in hook input | Yes | `session_id` in the Stop hook | Stop hook lookup and waiter check (wave 2); resume hook | Those hooks do nothing | Today's behaviour |
| `installed_plugins.json` | Yes | The update dot | The server a waiter restarts (wave 2) | The dot goes quiet | The waiter's own version, as today |
| `/reload-plugins` | Its effect on background tasks is not stated | The remedy the update dot names | - | - | A restart |
| The shell's folder after a `cd` | Reset outside the working folders | The board lookup | The board lookup, checked by the record | - | The record |
| Skill text after compaction | The first 5,000 tokens are kept (about 20 KB of the 74 KB skill) | "Wake-up" survives; "Several sessions" does not | New waiter rules go into "Wake-up" | - | - |
| Background tasks | End with the process; not restored on a resume | The waiter | The waiter; the Stop hook checks it runs | - | The resume hook |

Wave 1 depends only on the conversation id, which the board has used since 0.23, and on files that exist today.

## 2.7 Roy's remarks, and where they land

| Remark (12-17) | Reading | Where it lands |
|---|---|---|
| Leans on unverified internals | Wave 1 uses only the id; each hook in wave 2 gets a scratch test first | Wave 2 tests |
| Replaces folder pointers by session binding | The folder keeps deciding; the record only stops a waiter or answers when no pointer is found (form b) | Wave 1, D15 and D11; binding first stays later |
| Replaces "not listening" by a busy state | The mark stays | Later (D8) |
| Replaces a topic as one item by topic cards | A topic is one decision item, as 0.26.4 says; side work is sub-cards, which 0.28.0 to 0.32.1 now show and move | D5, reduced to sub-cards across sessions |
| Replaces the plugin-cache install by a launcher | Auto-update (0.26.5) and the update dot (0.29.0) stay the delivery | Later (D14); the bug that is real today is D23 |
| Split it: wave 1 now, wave 2 on incidents | Agreed, with two additions to wave 1 (D15 B, D11 B) and one skill fix (D19) | Part 3 |
| Show it on chip and tab, maybe hover or an info click | Agreed: an info click with a one-line hover; on a one-session board the header chip, since chips and tabs show only with two sessions | Wave 1, D1 |

# Part 3. Waves

Each wave is one pull request from us, built on Roy's latest main, with its tests. A later wave is built only when an
incident shows the need, and the incident is written into its pull request.

## Wave 1: who holds a name, and which board a waiter waits on

| # | Step | From | Decision | Size (code / tests, lines, estimated) |
|---|---|---|---|---|
| 1 | Session record beside `claude_ids.json` | Roy | D1 | 45 / 50 |
| 2 | The record on the page: info click, one-line hover, a mark for two abnormal states | Roy | D1 | 55 / 40 |
| 3 | The waiter's first line names the board, flushed | Roy | D15 | 12 / 25 |
| 4 | Tests: 12-16 13:32 reproduced, mixed versions both ways | Roy | D20 | 0 / 60 |
| 5 | The check: a waiter ends when its conversation is recorded on another board and never on this one | us | D15 B | 30 / 50 |
| 6 | No pointer: use the one board the conversation is recorded on | us (Roy's wave 2 step 4) | D11 B | 10 / 30 |
| 7 | Skill: a refusal is not retried | us | D19 | 8 skill lines |

Roy's steps alone are about 110 lines of code and 175 of tests; all seven about 150 and 255. Steps 5 and 6 read two
kinds of file that exist today (each board's `claude_ids.json` and the boards registry) and add no file and no
command. If Roy keeps wave 1 to his steps, 5 and 6 go together as the first step of wave 2, and the wave 1 test does
not present the wrong-pointer case as fixed.

What wave 1 does not do: send a command to any board other than the folder's, add hooks, or touch install and
versions. Its code reads the conversation id through Roy's adapter (`agent.current().session_id()`) and leaves
incoming team cards out, as `owns()` does.

## Wave 2: only if incidents still need it

In this order; each after its scratch test where one is named.

| Step | Incident that brings it | What it does | Decision |
|---|---|---|---|
| 2a. Stop hook finds its board through the record | A conversation working from a sibling worktree whose turns never reach the board | Posts when its `session_id` holds a name on the board; one change in `board_folder_of` | D21 |
| 2b. Stop hook checks a waiter runs | `/reload-plugins` or a restart ends a waiter, again | At turn end, no `board.py wait` among the background tasks: tell the conversation to start one | D22 |
| 2c. Resume line | A resumed conversation deaf until asked, again | The existing `SessionStart` hook also gives the board line after a resume or a compaction | D10 |
| 2d. The installed version's server | A server back on an old version after an update (today the update dot shows it) | A waiter restarts the installed version's server, not its own | D23 |
| 2e. `closedAt` on the record | A closed tab coming back after 600 s or a server restart | The record keeps the close | D10 |
| 2f. Move cards when closing a tab | Cards brought back by hand after a close | The close dialog offers "Move its open cards to <session>" | D3 |
| 2g. Missing-hook mark | A conversation whose turns never reach the board, again | Marks a session whose waiter runs with no hook report | D9 |

## Later: each comes back with the incident it fixes

| Step | Incident that would bring it back | Decisions |
|---|---|---|
| Naming rules: refuse a second name, ask at once when the home name is held | A name taken by the wrong conversation again | D2, D7 |
| Binding first, redesigned | A conversation's first waiter lands on a wrong board and stays | D11 |
| Machine registry of sessions, `board.py servers`, `board.py open` | Boards that cannot be found or cleaned up by hand | D12, D16, D17 |
| Launcher, code record, pin | A running conversation fails on old code after an update despite the update dot | D14 |
| Instances for test boards | Testing a river-board change disturbs the live board | D16, D18 |
| Sub-cards across sessions | A sub-card owned by another session than its parent, whose replies wake the wrong waiter | D5 |
| Listening during a turn | Replies waiting long on a busy session | D8 |
| Move to session and fork from the card, Sessions tab | A card to hand to another conversation | D3, D4 |

# Part 4. Decisions

| Id | Decision | Recommended | Wave | Roy | Status |
|---|---|---|---|---|---|
| D1 | The session record | A: beside `claude_ids.json`, info click | 1 | wave 1 | open: keep `claude_ids.json`? |
| D15 | A waiter on a board that is not its conversation's | B: the check | 1 | first line only | open |
| D11 | No board found from the folder | B: the one recorded board | 1 with D15 B, else 2 | wave 2 | open |
| D19 | The skill and a waiter's refusal | A: not retried | 1 | - | open |
| D20 | The incident the wave 1 test reproduces | A: 12-16 13:32 | 1 | "one of the six" | open |
| D21 | The Stop hook outside the board's folder | A: through the record | 2 | - | proposed |
| D22 | A conversation that believes it listens | A: the Stop hook checks | 2 | - | proposed, after a test |
| D10 | Reconnecting after a restart | A: resume hook | 2 | wave 2 | ruled A, after a test |
| D23 | Which version a restarted server runs | A: the installed one | 2 | - | proposed |
| D3 | Moving a card to another session | A: from the tab close first | 2, later | wave 2 | proposed |
| D9 | A conversation without the plugin's hook | detect it | 2 | - | ruled |
| D2 | One conversation, several names | B: refuse | later | - | ruled B |
| D7 | `/board` with no name | A: ask at once | later | - | proposed |
| D4 | Forking a card's work | A: the command on the card | later | not now | proposed |
| D5 | Sub-cards | A: across sessions only; the rest is built (0.28.0 to 0.32.1) | later | not now | proposed, reduced |
| D6 | Folder and memory | A: the board does not copy memory | - | - | proposed |
| D8 | A busy session and new replies | C | later | not now | ruled C |
| D12 | Machine registry | not needed for waves 1 and 2 | later | not now | proposed |
| D13 | One server per board | A: as today | - | - | proposed |
| D14 | New versions in running conversations | A: launcher on top of today's auto-update and update dot | later | not now | proposed |
| D16 | Several boards: live and test | A: instances | later | not now | proposed |
| D17 | Where a board lives | A: only in a project folder | later | - | proposed |
| D18 | Instances | A, naming form a | later | not now | ruled form a |

Rulings from the person on 12-17 for the later waves: Q1 B (`/clear` marks the session ended), Q2 B (refuse a
second name), Q3 A (accept a name whose holder is not listening, and show it), Q4 C (a new version applies
automatically, shown on the page with a pin), Q5 C (test in a VS Code tab with an instance; a `--plugin-dir` terminal
for changes to hooks, the command file or `plugin.json`).

## Wave 1 decisions

### D1. The session record

**Question.** How does anyone see which conversation is behind a session name?

**Situation.** 12-16 13:32: the start message for `river-board-mgmt` went into conversation d159aa24, which already
held `genai-ingest`. For a quarter of an hour two names led to one conversation, and the conversation opened for W8
and W9 held none. The page showed nothing; it was found when the person asked.

<!-- FIG:names -->

**Where it runs.** The server writes the record when a waiter connects and leaves; the page shows it.

**What changes.** A record per name, in a file beside the board's data, written whole by the server under its lock
like `claude_ids.json`: conversation id (checked against `^[A-Za-z0-9-]{1,100}$`, since it is shown in a command to
copy), the folder the waiter was started in, the last connect and the last leave, the previous id and when it
changed. It reaches the page in the `listening` event, which already goes to every page when a waiter connects or
leaves; snapshots and the read-only copy read collections, so the record stays out of both.

On the page: the header's listening chip, which every board has, carries the home session's record; on a board with
two or more sessions, each owner chip and tab carries its own. A one-line hover ("d159aa24 · listening since 13:32 ·
started in indigo-platform") and an info click that opens the detail with `claude --resume <id>` to copy. Two states
show without hovering, as a mark like "not listening": one conversation holds two names, and the conversation
behind a name changed while the previous one was seen minutes before.

<!-- FIG:mock -->

**Options.**

- **A. Record beside `claude_ids.json`.** About 100 lines of code and 90 of tests. An older server that comes back
  (a waiter restarts the server from its own version, case R) still reads and writes `claude_ids.json`, and the
  meters keep reading it.
- B. Record in place of `claude_ids.json`. About 8 lines fewer. Each time an old server comes back it starts with no
  ids and the record goes stale without anyone seeing it.
- C. The conversation id becomes the identity and the name a label. Every `owner` changes. Not recommended.

**Recommendation.** A, with the info click as the way in and the hover as a summary. Remove `claude_ids.json` in a
later release, after D23.

**Roy.** Wave 1: "the conversation behind the session name, on chip and tab, maybe on hover or an info click".

**Ruling.**

### D15. A waiter on a board that is not its conversation's

**Question.** When the folder finds a board, and it is not the conversation's, what happens?

**Situation.** Case W, run on throwaway boards: board Outer in `proj`, board Inner in `proj/sub`. Conversation
`alpha` listened on Outer, its waiter ended, and it was started again from `proj/sub/deeper`. The waiter connected
to Inner, printed nothing and kept running; Outer showed nobody listening. In real use: a `.claude/board.json`
tracked by git, so every `git worktree add` copies it and a waiter there makes an empty board; a board in a
workspace root, which every folder below it without a nearer pointer reaches; or Roy's case, if his subfolder held a
pointer.

**Where it runs.** `board.py wait`, before its first connect, only when no `--project` is given.

**What changes.** One function reads the boards registry and, for each board whose folder still has a pointer, its
`claude_ids.json`, and returns the boards where this conversation's id is recorded. No server is started and no
request made. The check runs before the connect, because the connect itself records the id on the wrong board.

**Options.**

- A. The first line only (Roy's wave 1). The waiter prints "Listening on Inner (proj/sub) as alpha". A running
  waiter's output reaches the conversation only when the task ends or the conversation reads it, so the skill
  would add a read after every start: one more tool call per wake, kept only as long as the rule is remembered.
  About 12 lines.
- **B. The check.** The waiter ends at once with a new exit code 5 when this conversation is recorded on at least
  one board and not on the one the folder found: "This conversation is alpha on Outer (proj) and has never listened
  on Inner (proj/sub), the board found from this folder. To listen on its own board: `board.py wait --project proj
  --session alpha`. To join this one: `board.py wait --project proj/sub --session alpha`." With `--project` it starts,
  and is not refused there again. About 30 lines and 50 of tests.
- C. Binding first: the id decides for every command. About 150 lines and 150 of tests. A test on a scratch board
  with `RIVER_BOARD_HOME` forgotten goes to the live board without a word.

**Limits of B.** A conversation's very first waiter is in no record, so a first wrong board is not caught; the first
line and the "not listening" mark remain there. After one connect to a wrong board (before this change, or through
`--project`) the conversation is recorded on both and is not checked between them.

**Recommendation.** B in wave 1, with A's first line kept as information ("listening here since 12-16 13:32", or
"first time on this board"), not "n open cards of yours": a just-joined session has no card yet, and a waiter under
the home name counts every unowned card as its own.

**Roy.** Wave 1 = the first line; "binding by session in place of pointers: not now". B is not binding: the folder
still decides, and the record can only stop a waiter.

**Ruling.**

### D11. No board found from the folder

**Question.** When no pointer is found in the folder or above it, what happens?

**Situation.** 12-17 09:50: `llm-evalutors` started its waiter from
`indigo-worktrees/evaluator-try/indigo-core/packages/evaluation/src/indigo/evaluation`, a sibling of
`indigo-platform`. 0.24.1 made an empty board there; 0.26.2 and later end with exit 1 "No board here" (case S), and the
skill's rule then starts it again in the same folder.

**Where it runs.** `board.py`, where it looks for the pointer (`board_project`), for every command.

**What changes.** With no pointer, the function of D15 is asked for the boards this conversation is recorded on.
Exactly one: use it and print "No board here or above: using indigo-platform (`/Users/.../indigo-platform`), where
this conversation is llm-evalutors". Several: exit with the list and ask for `--project`.

**Options.**

- A. As today (since 0.26.2): refuse. The conversation must `cd` or pass `--project`.
- **B. The one recorded board.** About 10 lines on D15's function, 30 of tests. "Exactly one" rather than "the newest":
  it needs no time field and never guesses between two boards.
- C. Binding first (as D15 C).

**Recommendation.** B, in wave 1 when D15 B is in, since it shares its function; otherwise in wave 2 with D15 B as
one step. If only one of the two goes in, take D15 B: case S already fails loudly.

**Roy.** Wave 2, step 4: "a session in a sibling worktree finds its board through the record, when no pointer".

**Ruling.**

### D19. The skill and a waiter's refusal

**Question.** What does the conversation do when its waiter refuses?

**Situation.** "Wake-up" in `SKILL.md` says: "If it ends with any other error, say so once in the chat and start it
again". Since 0.26.2 the 12-17 waiter ends with exit 1 "No board here"; the rule starts it again in the same folder,
which fails the same way.

**Where it runs.** The skill text, in "Wake-up".

**What changes.** "No board here" (exit 1) and exit 5 (D15) are not retried: run the command the waiter printed, or
`cd` to the board's folder, and say so in the chat. In "Wake-up", since after a compaction only the first part of the
74 KB skill is kept, and "Wake-up" is in it.

**Options.** **A. Add the rule** (about 8 lines). B. Leave it: a refusal is retried until someone notices.

**Recommendation.** A, in wave 1, with or without D15 B: 0.26.2 introduced the refusal and nothing tells the
conversation what to do with it.

**Ruling.**

### D20. The incident the wave 1 test reproduces

**Question.** Roy asks for "a test that reproduces one of your six incidents and passes with the change". Which one?

**Situation.** The earlier draft picked Roy's subfolder case and asserted the printed first line. That test passes
while the reply still goes unread, and Roy's case is not one of the six and its mechanism is not known.

**Options.**

- **A. 12-16 13:32 (two names, one conversation).** Two waiters connect with one id under two names: the record of
  each names the other and the page marks both (a page test under node). Fails on 0.32.1, passes after. With D15 B and
  D11 B also: the W case ends with exit 5 and connects to nothing; the 12-17 case (a write from the board's folder,
  then `wait` from a sibling folder with no pointer) reaches the board. Each asserts where the waiter ends up.
- B. The nearer-pointer case, asserted on the printed line.

Both with mixed versions: a 0.32.1 `board.py` against the new server gives a record without the folder; the new
`board.py` against a 0.32.1 server waits as before, and D15 and D11 still work from `claude_ids.json`. The first-line
test reads the output while the waiter still runs (the line must be flushed).

**Recommendation.** A.

**Ruling.**

### Question for Roy

Did the subfolder hold a `.claude/board.json` before his waiter started there, and which version ran? No: 0.26.2
fixed his case (case S), and the incident row says so. Yes: it is a case W incident, and D15 B is its fix.

## Wave 2 decisions

### D21. The Stop hook outside the board's folder

**Question.** How do turns reach the board from a conversation started outside the board's folder?

**Situation.** A conversation started in a sibling worktree works on its card through `board.py --project`, and the
card's turns stay empty: the Stop hook looks for a pointer only in `CLAUDE_PROJECT_DIR`, on purpose, so that
conversations below a board that are not on it do not feed it.

**What changes.** The hook has `session_id`: post when that id holds a name on a board, found with D15's function.
That lets in exactly the conversations that are on the board. Since 0.30.0 the hook gets its id and folder from the
adapter (`hook_session`) and finds its board in one function (`board_folder_of`), which is the one place to change.
About 10 lines.

**Recommendation.** A, in wave 2, before D9: without it, D9 marks every such conversation as missing its hook.

### D22. A conversation that believes it listens

**Question.** How does a conversation learn that its waiter is gone?

**Situation.** 12-16: `/reload-plugins` ended `river-board-mgmt`'s waiter; a VS Code restart ended every waiter.
Every update now asks the person to type `/reload-plugins` in each session (the update dot). Three of the seven incidents are a waiter that
ended while the conversation went on.

**What changes.** The Stop hook already runs at every turn end, and its input lists the conversation's background
tasks. For a conversation the record knows, no `board.py wait` among them: tell it to start one. The adapter reads
the hook input, and a saved Stop hook input exists for tests (`tests/fixtures/claude/stop_hook.json`). About 25
lines.

**Options.** **A. The Stop hook checks.** First, in a scratch project: what `background_tasks` holds for a waiter, and
that honouring `stop_hook_active` prevents a loop. B. Only the resume hook (D10).

**Recommendation.** A, after the test. It covers more incidents than D10, with the hook that exists.

### D10. Reconnecting after a restart (ruled A)

A `SessionStart` hook for `resume` and `compact` gives the conversation its board line: board, session, how to start
the waiter, its exit codes. The plugin has a `SessionStart` hook since 0.27.0, for the meters; the board line goes into
that entry, with `source` checked. First a test in a scratch project: that `source: resume` arrives, and whether
`asyncRewake` exiting 2 wakes a resumed conversation that has no message. Without the wake it gives a line the
conversation reads at its next turn, which is also when D22 would act; then D10 can move to later. A session whose
tab was closed does not rejoin: `closedAt` on its record, not a 600-second mark in memory. Since 0.33.0 the plugin's
`SessionStart` has a second entry, `board_hooks.py start --agent claude`, which records the conversation id with the
server and, for Codex only, returns the board status and waiting replies; the board line for Claude Code goes into the
same `start()`.

### D23. Which version a restarted server runs

**Situation.** Case R, run on throwaway boards: the server ended while a waiter was connected; within seconds the
waiter started it again, from the folder of its own code. A waiter lives as long as its conversation, so after an
update the board's server can come back on the version of the oldest conversation still listening, until a command
from a current conversation replaces it.

**What changes.** The waiter starts the installed version's server, which the server already finds
(`installed_version`, 0.26.5). About 20 lines. Before any wave that changes a stored file. Since 0.29.0 the update dot
shows this case to the person ("installed X, the server runs Y"); this step prevents it.

**Recommendation.** A, in wave 2.

### D3. Moving a card

Move under (0.31.0) changes a card's number and parent, not its owner; this action is named "Move to session" so the
two are not confused.

- **A.** "Move to session" on the card writes an answered item of kind `moved`, so the new owner's waiter wakes for it
  (a waiter wakes on an unread reply of a card it owns; a moved card with nothing unread wakes nobody). The tab close
  offers the same for its open cards: wave 2, when its incident comes; archiving is reversible today.
- B. A two-step move with a handoff from the old owner. Stalls when the old owner is not running.

### D9. A conversation without the plugin's hook (ruled: detect it)

Every hook run reports `{event, version, at}` for its conversation. A session whose waiter connected with no hook
report is marked "no river-board hook: type /reload-plugins, or restart". Last in wave 2, after D21.

## Later decisions

### D2. One conversation, several names (ruled B)

Situation: 12-16 13:32 (D1). Refuse a second name for a conversation that holds one: its waiter ends with "this
conversation is X on this board". Built with moving cards (D3), so a person who wants both sets of cards moves them.
Wave 1 shows it; refusing it waits. A related gap: a waiter ends at every wake, so while its holder handles a reply
the name is free and another conversation can take it; the holder's restart is then the one refused.

### D7. `/board` with no name

Situation: conversations that never named themselves all act as the home session. **A.** A held home name makes the
skill ask at once, offering the conversation's title; no silent claim, no 15-second wait. B: always ask. C: name it
automatically.

### D4. Forking a card's work

**A.** The card shows `claude --resume <id> --fork-session -n <name>` and a first message with the board folder and
the name, since a fork gets a new id. B: document it only.

### D5. Sub-cards

A topic put to the person is one decision item (0.26.4). Side work under a card is a sub-card. Most of the first
form of this decision is built since it was written: sub-cards show as chips on their parent (0.28.0), spin-offs are
numbered under their card (0.27.0), Move under (0.31.0), a plain parent keeps `lastSub` so no label is given twice
(0.31.0), a family stays together in the list (0.31.1), and ← and → on the grip move a card out and under, keeping
its old label when it returns (0.32.0, 0.32.1). What remains: a sub-card owned by another session than its parent,
whose waiter wakes for it and where its chip shows. **A.** Decide it with D3. B: nothing.

### D6. Folder and memory

A conversation's memory is Claude Code's, per folder; the board does not copy it. The record holds the waiter's start
folder.

### D8. A busy session (ruled C)

The session keeps its turns short and hands long work to an agent, so its waiter is back between turns. Listening
during a turn needs a test first.

### D12. Machine registry

The lookup of D15 and D11 works from each board's own file and the existing boards registry, so waves 1 and 2 need
no sessions registry; a per-board file also disappears with its board. **A**, later: `sessions/` beside `boards/`,
only if binding first comes back.

### D13. One server per board

**A.** As today. One server for the machine fixes none of the incidents.

### D14. New versions in running conversations

**A**, later, on top of today's auto-update and update dot: one launcher per home, outside the cache, finds the code to run from a code record
that follows the newest installed version unless pinned (`install --from <folder>`: a clone, a rollback, a test).
Code is told apart by folder, not by version number; a target that fails to import falls back loudly. B: as today.

### D16. Several boards: live and test

**A**, later: each test board in its own instance (D18). Today `RIVER_BOARD_HOME` and a scratch folder already isolate
a test board; the consultation's run used two such boards and touched nothing else.

### D17. Where a board lives

**A.** Only in a project folder the person picks, never in a worktree; a conversation in a worktree reaches its
project's board (D11). `board.py open` writes the pointer and refuses a folder that has one. The skill also says to
keep `.claude/board.json` out of git, which neither `SKILL.md` nor the README says today.

### D18. Instances (naming form ruled a)

**A**, later: the live instance stays `~/.claude/river-board/`; a test instance is
`~/.claude/river-board/instances/<name>/`, named once per conversation with `/river-board:board instance <name>`.
B: `RIVER_BOARD_HOME` only, as today.

## Costs and limits

| Cost | Wave | Limited by |
|---|---|---|
| A record per name beside `claude_ids.json` | 1 | Server-written only; `claude_ids.json` removed after D23 |
| One read of a few small files per waiter start | 1 | Only `wait` without `--project`; no server started, no request |
| One refusal the first time a conversation starts a waiter on a second board | 1 | The message gives both commands; with `--project` it is not refused there again |
| A first wrong board is not caught | 1 | The first line and the "not listening" mark |
| Scratch tests before D22 and D10 | 2 | Fifteen minutes each; the results written into the decision |
| Launcher, record, pin | later | Built only with its incident |

## Build and test

- Each wave: a worktree cut from Roy's latest main, one pull request with its CHANGELOG lines and version bump,
  `tests/test_board.py` (server, waiter, page under node), and a check on throwaway boards in a scratch folder with
  `RIVER_BOARD_HOME` set there.
- The live board runs from the clone's main; no wave is tried on it before its pull request is merged.
- Unit baseline on the branch at f63893e (0.33.0 merged): 529 tests, OK, 1 skipped.

| Decision | Test that would catch a regression |
|---|---|
| D1 | Waiters connect as X with id C, then with id D: the record holds D, the previous id C and since when; snapshot and mirror hold no record; an id outside the pattern is refused |
| D1 page | Two names with one id: both chips carry the mark |
| D15 | The W case ends with exit 5, connects to nothing and records nothing on Inner; `--project` to either board passes; a conversation recorded on both passes; no id passes |
| D11 | The 12-17 case reaches the one recorded board and prints the line; two recorded boards and no pointer lists both |
| D15 first line | Read while the waiter still runs |
| Mixed versions | 0.32.1 `board.py` against the new server; the new `board.py` against a 0.32.1 server |
| D21, D22, D10, D23 (wave 2) | Each with its saved hook input or its killed server, as named in the decision |

## Open questions

1. Roy: did his subfolder hold a pointer, and which version ran? (decides whether case W has an incident yet)
2. Does the id survive a compaction? `SessionStart` fires with `compact`; a one-minute check before wave 2.
3. What does `background_tasks` hold for a waiter, and does `asyncRewake` wake a resumed idle conversation? (D22, D10)
4. Why did `/reload-plugins` end a waiter on 12-16 and not on 12-17?
