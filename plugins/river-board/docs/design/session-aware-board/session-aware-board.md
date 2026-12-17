# Session-aware board

Status: design for discussion. Wave 1 is agreed with Roy as the next pull request; nothing is built yet. Checked
against river-board 0.26.5 (591ddb1). The independent review of round 1 is folded in
(`review/design-review-1.md`).

How to read it: Part 1 is the board as it works today. Part 2 is the target design: its concepts, how they relate,
how each is made and managed, what it gains and costs against today, and how robust it is to changes in Claude Code.
Part 3 is how we get there: small waves, each a pull request, each later one brought in only by an incident it fixes.
Part 4 lists every decision with its status and wave.

# Part 1. Today (river-board 0.26.5)

## 1.1 The concepts today

| Concept | What it is | Identity | Made by | Lives in | Ends when |
|---|---|---|---|---|---|
| Project folder | A folder that holds a board's pointer | its path | the person, when they open a board there | the disk | the person deletes the pointer |
| Pointer | `.claude/board.json`: `mode` (`local` or `joined`), title, home session name | the file | the conversation, by hand, at "Open a board" (no `board.py` command writes it) | the project folder | deleted by hand |
| Board | The data: one file per document, `.claude/board/data/<collection>/<id>.json` | its project folder | the server, at the first write | the project folder | the folder goes |
| Server | `board_server.py`: serves the page, the only writer, sends one event stream | port, pid and token in `.claude/board/server.json`; `server.lock` keeps it to one | any `board.py` command, when none answers | a process | 30 minutes with no page and no waiter; replaced by a newer `board.py` |
| Registry | `~/.claude/river-board/boards/<hash>.json`: folder, title, home session, start time | a hash of the folder | the server, at every start | `~/.claude/river-board/` (or `$RIVER_BOARD_HOME`), beside the status line scripts of `meters-setup` | `board.py boards` drops an entry whose folder has no board |
| Page | `board.html` in a browser | the server's address | the person | the browser | closed |
| Session | A name that owns cards; the pointer's name is the home session | the name | the person ("work on the board as X"), or the home name | `owner` on cards; `claude_ids.json` maps name to conversation id (written when a waiter connects, read only for the meters) | its tab is closed: its open cards are archived, `owner` kept |
| Conversation | One Claude Code conversation | `CLAUDE_CODE_SESSION_ID`, the same id the hooks get | the person | Claude Code | closed; `/clear` and a fork give a new id |
| Waiter | `board.py wait --session <name>`, a background task of the conversation | the name: a second waiter for a name is refused (409, exit 3) | the conversation, at the end of each turn | a process | at every wake; with the conversation (exit 2); when its tab is closed (exit 4) |
| Card | A work stream: `streams/<id>`, `owner` = a session name, numbered `W<n>` | `W<n>` | a session or the person | the board | archived |
| Sub-card | A card with `parent` and `sub`, numbered `W<n>.<k>`; made for a recurring card's runs, works under any card | `W<n>.<k>` | `board.py new-card --parent` | the board | archived |
| Item | An ask, a decision, a note or a reply on a card | its id | a session or the person | the board | closed |
| Topic | One problem put to the person for a ruling: one decision item, written by the lessons in `topics.md` (0.26.4) | the item | a session | the board | the item is closed |
| Transcript, turns | `talk` lines (Claude's carry `sid`, the conversation id) and the full text of a turn (`turns`, from the Stop hook) | their ids | `board.py`, the Stop hook | the board | kept |
| Hooks | `Stop` only: sends a turn's text to the board | - | Claude Code, from `${CLAUDE_PLUGIN_ROOT}/hooks/hooks.json`, when the conversation's process starts | Claude Code | the process ends; `/reload-plugins` reloads them |
| Plugin code | `board.py`, server, page, hooks, skill | its version | `claude plugin install river-board --marketplace roy651/cc-plugins`; updates by Claude Code's auto-update (0.26.5) | the plugin cache, one folder per version | an old folder is removed 14 days after an update unless a session still uses it |

## 1.2 How the pieces work together

<!-- FIG:today -->

How a command finds its board and its code today:

1. **Board:** the folder the command runs in, or its nearest parent with a pointer (0.26.2), as git finds a
   repository. A pointer with `mode: joined` sends it on to another folder's board. With none it refuses and writes
   nothing. The Stop hook takes its start folder as it is, with no upward search.
2. **Code:** the skill names `<this skill's folder>/board.py`, the folder of the version the conversation loaded. The
   hooks run from `${CLAUDE_PLUGIN_ROOT}` of the version the process registered.
3. **Server version:** a `board.py` newer than the running server replaces it. An older one works against a newer
   server and says nothing.
4. **New version (0.26.5):** Claude Code's auto-update puts it on disk. The server reads
   `~/.claude/plugins/installed_plugins.json`, and the page header says "river-board X is installed: type
   /reload-plugins in your sessions". Each running conversation stays on its old code and hooks until the person
   types `/reload-plugins` in it or restarts it.

How a conversation and a card talk: the person replies on the page; the server stores it at once; the session's
waiter wakes and ends, which tells the conversation; the conversation reads the reply, acts, writes back through
`board.py`, and starts its waiter again at the end of its turn. A busy conversation has no waiter until its turn
ends.

<!-- FIG:messages -->

## 1.3 What went wrong, 16 and 17 December

Seven times a session stopped hearing its cards, or never started. Each was found only when the person asked the
conversation why it did not answer.

| When (UTC) | What happened | Cause |
|---|---|---|
| 12-16 13:32 | The start message for `river-board-mgmt` went into the wrong conversation (d159aa24), which then held two names | A name belongs to whichever conversation starts its waiter, and nothing shows which |
| 12-16 | The `testing` conversation (a8c6056c) wrote 47 talk lines and 0 turns reached the board | Its process started under 0.9.0; hooks are registered at process start |
| 12-16 | `/reload-plugins` in `river-board-mgmt` ended its waiter | The waiter is a background task of the conversation. A second `/reload-plugins` on 12-17 did not end it, so the effect is not constant |
| 12-16 | A VS Code restart ended every waiter; `river-board-mgmt` stayed deaf until asked | A resumed conversation starts its waiter only at its next turn |
| 12-16 16:09 | A board server started in `indigo-worktrees/os-prep-references/indigo-plugin-base` (registry entry; the folder is gone) | As the 12-17 case, as far as the registry shows |
| 12-17 09:50 | `llm-evalutors` listened for 51 minutes to an empty board it had just made; its T2 and T7 replies went unread | Below |
| 12-16 (Roy) | Roy's session waited on a board in a subfolder; its replies were lost the same way | The nearest pointer up from the shell's folder was the wrong board, and nothing said so |

The 12-17 case, from that conversation's transcript (b2bb8234) and the processes:

1. 09:50:43: it wrote to its card with `cd /Users/sela/workspace/git/ops/indigo-platform; python3 <cache>/0.24.1/.../board.py ...`. Right board.
2. 09:50:47: Claude Code put its shell back in its last folder, `indigo-worktrees/evaluator-try/indigo-core/packages/evaluation/src/indigo/evaluation`.
3. 09:50:56: it started `python3 <cache>/0.24.1/skills/board/board.py wait --session llm-evalutors` with no `cd`.
4. 0.24.1 took the current folder as the project, started a new server there (port 49588) and wrote an empty board.
   0.26.2 refuses this; but `indigo-worktrees` is not under `indigo-platform`, so 0.26.2 would still not have
   reached the board.
5. The real board had no waiter for `llm-evalutors`: the page marked it "not listening", the conversation believed
   it was listening.
6. 10:41:50: the person asked "did you receive W12 latest asks?".

What the cases share: a conversation finds its board by the folder its shell happens to be in, finds its code by
the folder its skill was loaded from, and listens through a background task its own process can lose. All three
drift, and nothing tells the conversation.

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
 └── instance            live: ~/.claude/river-board/      test: ~/.claude/river-board/instances/<name>/
      ├── code record     code.json: which code folder this instance runs (pinned or following the installed one)
      ├── registry        boards/: one entry per board        sessions/: one binding per conversation
      └── board           one per project folder the person picks (pointer + .claude/board/)
           ├── server     one per board, started on demand, replaced by newer code
           ├── session    a name; its record says which conversation holds it (id, folder, last seen)
           │    └── card  owner = the session name
           │         ├── item        asks, decisions, notes; a topic put to the person = one decision item
           │         └── sub-card    W<n>.<k>, side work under the card (parent and sub)
           └── page

conversation (Claude Code, id) ── holds ──> one session name on one board, in one instance
                               ── runs  ──> the code its instance's record names
```

| Concept | Identity | Made by | Managed by | Ends when | Changes from today |
|---|---|---|---|---|---|
| Instance | its folder | live: exists; test: `/river-board:board instance <name>` | `board.py instances` | the person deletes it | new |
| Code record | the instance | the first run of a new version, or `board.py install --from <folder>` (pins it) | the launcher | - | new |
| Board | its project folder | `board.py open` (writes the pointer with its instance) | the server | the person deletes it | pointer written by a command, not by hand; carries its instance |
| Server | the board | any command through the launcher | `board.py servers` (`--stop`, `--upgrade`) | idle, stop or replacement, each told to the waiters | stop and replace end the waiters with a reason |
| Session record | the name, on its board | the server, when a waiter connects | the server; shown on the chip and tab | the tab is closed (`closedAt`) | new; replaces `claude_ids.json` |
| Binding | the conversation id, in its instance | a foreground `bind` step when the conversation joins | `bind`, `leave` | the tab is closed, `leave`, or `/clear` (marked ended) | new |
| Card, item, sub-card | as today | as today | as today | as today | a moved card wakes its new owner; the parent lists its sub-cards |

Relations that hold everywhere:

- A conversation holds at most one session name at a time, on one board, in one instance.
- A session name is held by at most one conversation; a new holder takes it only when the old one is not listening,
  and the page shows the change.
- A project folder belongs to one instance; a test instance never drives the live board's server.
- A topic is an item; a sub-card is a card. Neither replaces the other.

## 2.3 Lifecycle, end to end

| Stage | Today (0.26.5) | Target | Wave |
|---|---|---|---|
| 1. Open a board | The conversation writes the pointer by hand | `board.py open --title --session` writes it with its instance and refuses a folder that has one | later |
| 2. Server | One per board, started by any command, replaced by a newer one, idle stop | The same; a stop or a replacement ends the waiters with a reason, so an old waiter cannot start the old server again | later |
| 3. A conversation joins | `/board`, "work on the board as X"; the waiter connects; `claude_ids.json` is written | The server records which conversation holds the name (id, folder, last seen) and shows it; later a foreground `bind` writes the binding and prints the board | 1, later |
| 4. A command finds the board | The shell's folder or its nearest parent with a pointer | The same, and the waiter names its board (wave 1); with no pointer, the conversation's record (wave 2); the binding first (later) | 1, 2, later |
| 5. Listening | A background waiter per turn | Its first line names the board, the name and its open cards | 1 |
| 6. Hooks | `Stop` only, from the version the process registered | One dispatcher for every event; `SessionStart` for resume and compaction gives the board line again | 2, later |
| 7. A new version | On disk by auto-update; the header note; `/reload-plugins` per conversation | Running conversations move to it at their next command through the launcher, with a pin for clones and tests | later |
| 8. Restart or resume | Waiters die with the process; deaf until a message | The resume hook tells the conversation to start its waiter; tested first | 2 |
| 9. Cards between sessions | A plain `owner` write | Closing a tab offers to move its cards (wave 2); move and fork from the card (later) | 2, later |
| 10. Leave or end | Closing a tab archives the cards; the end mark lives 600 s in memory | `closedAt` on the session record; `/clear` marks the session ended | later |

## 2.4 Folder pointers or conversation ids

Both stay. The question is which one a command asks first.

| Property | Folder pointer (today) | Conversation id (record or binding) |
|---|---|---|
| Survives a `cd` into a sibling worktree | No: the 12-17 case | Yes |
| Survives a wrong pointer nearer than the right one | No: Roy's case | Yes, when asked first |
| Survives a resume, a compaction | Yes | Yes for resume (documented); compaction not stated, `SessionStart` fires with `compact` |
| Survives `/clear`, a fork | Yes | No: a new id (documented); needs a rule (Q1: marked ended) and a bind line in the fork message |
| Two conversations in one folder | Cannot tell them apart; names do | Tells them apart |
| Works before the conversation ever joined | Yes | No: the first join needs the folder |
| A sub-agent | Same folder rules | Carries the parent's id (checked): follows the parent |
| Depends on in Claude Code | The shell's folder, which Claude Code resets after a `cd` | `CLAUDE_CODE_SESSION_ID` in shells and `session_id` in hooks: both documented, both used since 0.23-0.26 |

Reading: the folder is the right first answer for a conversation that never joined, and the id is the right answer
for one that did. Wave 1 adds the record and makes the folder's answer visible; wave 2 asks the record when the
folder has no answer; asking the id first comes back only if a wrong nearer pointer still captures a conversation
after wave 1.

## 2.5 New versions: 0.26.5 and the next step

0.26.5 solves **delivery**: one install command, auto-update puts a new version on disk, the page says so. It leaves
**activation** to the person: each running conversation keeps its old `board.py` and hooks until `/reload-plugins`
or a restart, and the note goes to the page, not to the conversation.

| Question | 0.26.5 | Target (later) |
|---|---|---|
| How a new version gets on disk | Claude Code auto-update | The same |
| How a running conversation starts using it | The person types `/reload-plugins` in each conversation | At its next command, through the launcher; `/reload-plugins` only for a new kind of hook |
| Where the version in use is read | `installed_plugins.json` | The instance's code record; `installed_plugins.json` and the cache are one input to it |
| A development clone | Not seen: "a server run from a newer checkout than the installed copy shows nothing"; on 12-17 the file said 0.26.2 while `/reload-plugins` loaded 0.26.5 from the clone | Pinned by `install --from <clone>`, shown on the page |
| A test of new river-board code beside the live board | Not covered | A test instance with its own record |
| Rollback | Reinstall an older version | `install --from <older folder>`, every conversation at its next command |
| What it adds | A function and a header note | A launcher, a record, a pin, a fallback, more tests |

0.26.5 is the right first step, and the target builds on it rather than replacing it. The launcher is worth its cost
when a failure shows that per-conversation `/reload-plugins` is not enough, or when testing river-board upgrades
beside the live board needs it.

## 2.6 Robustness to changes in Claude Code

| Claude Code feature | Documented | Used today | Used by the target | If it changes | Fallback |
|---|---|---|---|---|---|
| `CLAUDE_CODE_SESSION_ID` in shell commands | Yes; updated on `/clear` | Talk lines, waiter, meters | Session record, binding | The record and binding cannot be written | The folder rule, as today |
| `session_id` and `source` in hook input | Yes; sources startup, resume, clear, compact, fork | `session_id` in the Stop hook | Resume and compact hooks, `/clear` rule | Those hooks do nothing | Today's behaviour |
| `${CLAUDE_PLUGIN_ROOT}` in `hooks.json` | Yes | The Stop hook | One dispatcher | The plugin format changes for every plugin | - |
| `installed_plugins.json` | Yes (fields `scope`, `installPath`, `version`) | 0.26.5's header note | One input to the code record | The note and the input go quiet | The code record |
| Plugin cache layout and 14-day removal | Yes | - | The launcher lives outside the cache | A rollback target inside the cache disappears | Pin a folder outside the cache |
| `/reload-plugins` | Reloads plugins and hooks; its effect on background tasks is not stated (ended a waiter on 12-16, not on 12-17) | The remedy of 0.26.5's note | Only for a new kind of hook | The remedy changes | A restart |
| Auto-update | Yes, off by default | 0.26.5 | Delivery | Updates stop arriving | `claude plugin update` |
| The shell's folder after a `cd` | Reset to the start folder outside the working folders | The board lookup | The first join only | - | The id |
| Skill text after compaction | The first 5,000 tokens are kept | Later sections of the 68 KB skill are lost | The compact hook gives the board line again | - | - |
| Background tasks | End with the process; not restored on a resume | The waiter | The waiter | - | The resume hook |

The fewer Claude Code internals a step depends on, the earlier it can come. Wave 1 depends only on the conversation id,
which the board has used since 0.23.

## 2.7 Roy's remarks, and where they land

| Remark (12-17) | Reading | Where it lands |
|---|---|---|
| Leans on unverified internals: ids for a shell, `--fork-session`, `SessionStart` source `resume`, cache pruning | The id in a shell is already used by 0.26.2; `--fork-session`, the `SessionStart` sources and the 14-day removal are documented. Still unverified: a resume hook waking a conversation, `/reload-plugins` and background tasks, the id across a compaction | Tests before the step that needs each: the resume hook is wave 2 "once Claude Code sends source resume" |
| Replaces folder pointers and the parent lookup by session binding | The target keeps both and asks the id only where the folder fails | Wave 2 asks the record only when no pointer is found; binding-first is later, with its incident |
| Replaces "not listening" by a queued and busy state | The mark stays; the busy state was an addition (D8) | Later |
| Replaces a topic as one item (0.26.4) by topic cards | Two different things shared a word. A topic put to the person is one decision item, as 0.26.4 says. D5 was about side work under a card, which sub-cards (0.25.0) already allow | D5 renamed "sub-cards"; later |
| Replaces the plugin-cache install (0.26.5) by its own launcher and install | 0.26.5 stays the delivery; the launcher is about activation in running conversations | Later, with its incident |
| Split it: wave 1 now, wave 2 on incidents, the rest not now | Agreed | Part 3 |
| "Show it on the chip and tab" maybe on hover or an info click | Agreed: the chip shows the name; the details open on hover and on click | Wave 1 |

# Part 3. Waves

Each wave is one pull request from us, built on Roy's latest main, with its tests. A later wave is built only when an
incident shows the need, and the incident is written into its pull request.

## Wave 1: who holds a name, and which board a waiter waits on (next pull request)

What it does:

1. **Session record.** When a waiter connects, the server writes a record for its session name: conversation id,
   the waiter's folder (the waiter sends it), first seen, last seen, and the previous conversation id with the time
   it changed. Written by the server only, sent to the page, left out of snapshots and the read-only copy. It
   replaces `claude_ids.json`; the meters read it.
2. **On the chip and tab.** The chip and the tab keep the name. Hover shows "conversation d159aa24, folder …,
   last seen 14:02"; a click on the info mark opens the same with the resume command (`claude --resume <id>`) to
   copy. When one conversation holds two names, both chips say so in the same place.
3. **The waiter's first line.** "Listening on <title> (<folder>) as <name>: <n> open cards of yours". With no
   card of its own on that board it adds "no card of yours here: check this is your board". The skill tells the
   conversation to read that line after starting the waiter.
4. **Test.** One of the incidents, reproduced: Roy's case, a board in a subfolder nearer than the right one. The
   waiter started there names the subfolder's board and says it holds no card of this session; the record shows the
   folder. A second test: two connects under one name from two ids give the "previous" fields.

What it does not do: change how a command finds its board, add hooks, or touch install and versions.

## Wave 2: only if incidents still need it

| Step | Incident that brings it | What it does |
|---|---|---|
| 2a. Find the board through the record | A conversation in a sibling worktree, as on 12-17, under 0.26.5 | When no pointer is found, the command looks up the conversation's id in the session records of the registered boards and uses that board, with one printed line |
| 2b. Move cards when closing a tab | A closed tab whose cards had to be brought back by hand | The close dialog offers "Move its open cards to <session>" beside archiving |
| 2c. The resume hook | A resumed conversation deaf until asked, again | A `SessionStart` hook for `resume` tells the conversation its board session and to start its waiter. First a test in a scratch project that Claude Code sends `source: resume`, and whether `asyncRewake` can wake the conversation with no message |
| 2d. Missing hook detection (D9, ruled) | A conversation whose turns never reach the board, again | Every hook run reports for its conversation; a waiter with no hook report marks the session "no river-board hook: /reload-plugins or restart" |

## Later: each comes back with the incident it fixes

| Step | Incident that would bring it back | Decisions |
|---|---|---|
| Binding first: the id before the folder | A wrong nearer pointer still captures a conversation after wave 1 | D11, D15 |
| Machine registry of sessions, `board.py servers`, `board.py open` | Boards or bindings that cannot be found or cleaned up by hand | D12, D16, D17 |
| Launcher, code record, `install --from`, pin | A running conversation fails on old code after an update despite 0.26.5's note; a clone must run as the live code | D14 |
| Instances for test boards | Testing a river-board change disturbs the live board | D16, D18 |
| Sub-cards listed under their card, raise to a card | Side work lost in a card's transcript | D5 |
| Listening during a turn, hand-off to agents | Replies waiting long on a busy session | D8 |
| Move and fork from the card, Sessions tab | A person who needs to hand a card to another conversation | D3, D4 |
| Naming rules: refuse a second name, ask at once when the home name is held | A name taken by the wrong conversation again | D2, D7 |

# Part 4. Decisions

| Id | Decision | Status | Wave |
|---|---|---|---|
| D1 | A session record per name, written when a waiter connects | Recommended A; wave 1 as Roy split it | 1 |
| D2 | One conversation, several names | Ruled B (refuse), once moving cards exists; wave 1 only shows it | later |
| D3 | Moving a card to another session | Recommended A; the tab-close part is wave 2 | 2, later |
| D4 | Forking a card into a new conversation | Recommended A | later |
| D5 | Sub-cards (was "topics") | Recommended A, renamed | later |
| D6 | Folder and memory | Recommended A; the folder is in the wave 1 record | 1 |
| D7 | A conversation that runs `/board` with no name | Recommended A | later |
| D8 | A busy session and new replies | Ruled C (B optional inside it) | later |
| D9 | A conversation without the plugin's hook | Ruled: detect it | 2 |
| D10 | Reconnecting after a restart | Ruled A, after a test | 2 |
| D11 | Finding the board through the conversation | Record when no pointer (wave 2); binding first later | 2, later |
| D12 | Machine registry | Recommended A | later |
| D13 | One server per board | Recommended A (as today) | - |
| D14 | New versions in running conversations | Recommended A on top of 0.26.5 | later |
| D15 | A waiter on the wrong board | Wave 1: the first line names it | 1 |
| D16 | Several boards: live and test | Recommended A | later |
| D17 | Where a board lives | Recommended A | later |
| D18 | Instances | Recommended A; naming form ruled a | later |

Rulings from the person on 12-17 for the later waves: Q1 B (`/clear` marks the session ended), Q2 B (refuse a second
name), Q3 A (accept a name whose holder is not listening, and show it), Q4 C (a new version applies automatically,
shown on the page with a pin), Q5 C (test in a VS Code tab with an instance; a `--plugin-dir` terminal for changes to
hooks, the command file or `plugin.json`).

### D1. Session record (wave 1)

- **A.** The name stays the identity. The server keeps one record per name: conversation id, folder, first seen,
  last seen, previous id and since when. Written by the server only, sent to the page, outside snapshots and the
  read-only copy. Replaces `claude_ids.json`. Shown on hover and an info click on the chip and tab. When a waiter
  connects with an id other than the record's, it is accepted when the old holder is not listening and the page
  shows "now <id>, was <id> since <time>" (Q3 A). The title of a conversation, if any, comes from the meters
  feed's `session_name`; the tab label the person sets (`meta/sessionLabels`) stays as it is.
- B. The conversation id becomes the identity and the name a label. Every `owner` becomes an id. Not recommended.

### D2. One conversation, several names (ruled B)

Refuse a second name for a conversation that holds one: its waiter ends at once with "this conversation is
<name> on this board". Built with moving cards (D3), so a person who wants both sets of cards moves them. Until then
wave 1 shows it.

### D3. Moving a card

- **A.** "Move to session" on the card. The move writes an answered item of kind `moved` ("Moved from X to Y by
  you"), so today's waiter of the new owner wakes for it with no new waiter code, and reads the card's blocks,
  transcript and turns before acting. Closing a tab offers the same for its open cards (wave 2).
- B. A two-step move with a handoff written by the old owner. Stalls when the old owner is not running.

### D4. Forking a card's work

- **A.** The card shows the command, `claude --resume <id> --fork-session -n <name>`, and a first message that
  holds the bind line (board folder, name), since a fork gets a new id. B: document it only.

### D5. Sub-cards (was "topics under a card")

A topic put to the person is one decision item (`topics.md`, 0.26.4); that stays. Side work under a card is a
sub-card, which `parent` and `sub` already allow (`new-card --parent` works under any card).

- **A.** The parent lists its sub-cards; the line under a sub-card stops saying "recurring card" for a plain
  parent; "Raise to a card" clears `parent` and `sub`. A `lastSub` on a plain parent keeps a number from being
  given twice.
- B. Nothing: side work stays in items and transcripts.

### D6. Folder and memory

A conversation's memory is Claude Code's, per folder; the board does not copy it. The record holds the waiter's
folder (wave 1), and the fork command runs there.

### D7. `/board` with no name

- **A.** A held home name makes the skill ask at once, offering the conversation's title; no silent claim, no
  15-second wait. B: always ask. C: name it automatically.

### D8. A busy session (ruled C)

The session keeps its turns short and hands long work to an agent, so its waiter is back between turns. Listening
during a turn (B) is optional inside C and needs the mid-turn test first. The Stop hook's `background_tasks` can
make "busy" a fact.

### D9. A conversation without the hook (ruled: detect it; wave 2)

Every hook run reports `{event, version, at}` for its conversation. A session whose waiter connected with no hook
report is marked "no river-board hook: type /reload-plugins, or restart". One hook state per session: none, old,
current. This replaces the one-turn-late rule, which gave false marks for a waiter started twice in a turn and for a
conversation started outside the board's folder.

### D10. Reconnecting after a restart (ruled A; wave 2)

A `SessionStart` hook for `resume` and `compact` gives the conversation its board line: board, session, how to start
the waiter, its exit codes. First a test in a scratch project: that `source: resume` arrives (documented), whether
`asyncRewake` exiting 2 wakes the resumed conversation with no message, and whether VS Code sends
`initialUserMessage`. A session whose tab was closed does not rejoin: `closedAt` on its record, not a 600-second mark
in memory.

### D11. Finding the board through the conversation

- **Wave 2.** No pointer found: look up the conversation's id in the session records of the registered boards.
- **Later, A.** Binding first: a foreground `bind` at the first join writes `<instance>/sessions/<id>.json` and
  prints the board; commands ask `--project`, then the binding, then the folder. `/board` never moves a binding
  without asking; the waiter re-reads its binding at each ping and ends when it moved. A binding whose folder is gone
  is removed, with one printed line. `/clear` marks the session ended (Q1 B). The status line feed stays by folder.
- B. The folder only, as today.

### D12. Machine registry (later)

- **A.** `boards/` as today and `sessions/` for bindings; no copy of cards. The binding is written first, then the
  session record; a lookup that finds two bindings takes the newer and removes the other. Files carry a format
  number. B: a full ledger with cards. C: none.

### D13. One server per board

- **A.** As today. One server for the machine fixes none of the incidents.

### D14. New versions in running conversations (later, on top of 0.26.5)

- **A.** Delivery stays 0.26.5's. Activation: one launcher per home, outside the cache, runs the target in its own
  process (no exec, no extra process). It finds the instance first (`--instance`, binding, `RIVER_BOARD_NAME`,
  live), then that instance's code record. The record follows the newest complete installed version unless pinned;
  `install --from <folder>` pins it (a clone, a rollback, a test). Code is told apart by folder, not by version
  number. If the target fails to import, the launcher falls back to the newest working folder seen, then the skill's
  own folder, and says so loudly. The launcher handles `install` itself. Only the recorded code writes the
  launcher. A stop or a replacement ends the waiters with a reason. The release that brings the launcher registers
  every hook event on one dispatcher, so later hooks arrive without another restart. The page shows "river-board X
  in use since <time>" with a pin control (Q4 C). The notice to a conversation names a short "what changed" file,
  not the whole skill.
- B. 0.26.5 only. C: refuse older clients. D: warn only.

### D15. A waiter on the wrong board (wave 1)

The waiter's first line names the board, the name and its open cards, and says so when the session has none there.
The empty-board exit of the earlier draft is dropped: it could loop and fire on a new board.

### D16. Several boards: live and test (later)

- **A.** Each test board in its own instance (D18). `board.py servers` reads each board's state when asked (no copy
  in the registry), with `--stop` and `--upgrade`. An instance tests `board.py`, the server, the page and the
  bodies of hooks already registered; changes to `hooks.json`, the command file or `plugin.json` need a
  `claude --plugin-dir <worktree>/plugins/river-board` conversation with its own instance (Q5 C).

### D17. Where a board lives (later)

- **A.** Only in a project folder the person picks, never in a worktree or an effort folder; a conversation in a
  worktree reaches its project's board (D11). `board.py open` writes the pointer with its instance and refuses a
  folder that has one; a run of another instance refuses, so a test never drives the live server.

### D18. Instances (later)

- **A.** The live instance is `~/.claude/river-board/` as today (no move; `RIVER_BOARD_HOME` keeps its meaning; the
  status line scripts stay). A test instance is `~/.claude/river-board/instances/<name>/` with an `instance.json`.
  A conversation names its instance once, `/river-board:board instance <name>` (ruled a), which works once the
  conversation has loaded the release's command file (before that the text becomes a card). `RIVER_BOARD_NAME` at
  start sets the default. The waiter's first line and a page badge name any instance but live.
- B. `RIVER_BOARD_HOME` only, as today.

## Costs and limits

| Cost | Wave | Limited by |
|---|---|---|
| A session record per name to keep | 1 | Server-written only; replaces `claude_ids.json` rather than adding to it |
| The first line is read only when the conversation reads the task output | 1 | The skill says to read it after starting the waiter |
| A lookup across boards when no pointer is found | 2 | Only on that path; the registry already lists the boards |
| Tests in a scratch project before the resume hook | 2 | Fifteen minutes; results written into D10 |
| Launcher, record, pin, fallback | later | Built only with its incident; 0.26.5 stays the delivery |
| A rollback target in the cache lasts 14 days | later | Pin a folder outside the cache |

## Build and test

- Each wave: a worktree cut from Roy's latest main, one pull request, `tests/test_board.py` (server, waiter, page
  under node), and a check on a throwaway board in a scratch folder with `RIVER_BOARD_HOME` set there.
- The live board runs from the clone's main; no wave is tried on it before its pull request is merged.
- Mixed versions: every wave runs one test with 0.26.5's `board.py` against the new server and the new `board.py`
  against a 0.26.5 server.

| Decision | Test that would catch a regression |
|---|---|
| D1 (wave 1) | Waiters connect as X with id C, then with id D: the record holds D, the previous id C and since when; snapshot and mirror hold no record |
| D15 (wave 1) | A waiter started in a subfolder whose nearer pointer is another board prints that board and "no card of yours here" |
| D11 (wave 2) | The 12-17 case: a write from the board's folder, `cd` to a sibling folder with no pointer, then `wait`: it reaches the board and prints the line |
| D3 (wave 2) | Closing a tab with "move" sets the new owner; its waiter wakes once for the `moved` item |
| D10 (wave 2) | `board_hooks.py` with a saved `resume` input for a held name prints the board line; a closed session prints nothing |
| D9 (wave 2) | A waiter with no hook report marks the session; any hook report clears it |

## Open questions

1. Does Roy want the session record to replace `claude_ids.json` in wave 1, or beside it until a later wave?
2. Should a session record of a conversation not seen for a long time expire?
3. Does the id survive a compaction? `SessionStart` fires with `compact`; a one-minute check before wave 2.
