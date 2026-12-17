# Consultation: which pieces go in which wave, and whether binding by conversation comes first

2026-12-17. For the design note `docs/design/session-aware-board/session-aware-board.md` (commit 5538e0c) and Roy's
split of the same day. Code read: river-board 0.26.5 (Roy's main 591ddb1). The worktree's `plugins/river-board` is
identical to it at aa8fe38, so every line number below is 0.26.5's. Code paths are relative to
`plugins/river-board/`.

## Short answer

1. Binding first (the conversation id decides the board for every command) should not come first, and I would not
   build it as D11 A describes it. It is more robust than Roy's step 4 in one class of cases only, and it adds a new
   way to send a command to a board other than the one in the folder the conversation is working in.
2. That one class is real, and it is the only silent one left in 0.26.5: a pointer is found, and it is not the
   conversation's board. Roy's step 4 is never asked there, and wave 1 as written only prints a line into the output
   of a background command. Verified by a run on throwaway boards (case W below).
3. The smallest form that covers the class: the folder keeps deciding, and the record can stop a waiter. About 30
   lines in `board.py`, reading two kinds of file that exist today (`claude_ids.json` of each board and the boards
   registry). I recommend it for wave 1. With it in place, Roy's step 4 is about 10 more lines on the same function.
4. For the rest I agree with Roy's split. I change the order inside wave 2, and wave 1 needs four details settled:
   keep `claude_ids.json`, send the record in the `listening` event, flush the first line, and name 12-16 13:32 as
   the incident its test reproduces.

## Ranked table

Sizes are estimates from reading the code each item would touch; nothing was built. "code / tests" in lines.

| # | Item | Wave | Reason | Size (code / tests) | Risk to existing behaviour |
|---|---|---|---|---|---|
| 1 | Session record written when a waiter connects, beside `claude_ids.json` (Roy 1) | 1 | Every other item reads it; today only name to last id is kept | 45 / 50 | Low while `claude_ids.json` stays; medium if it is replaced, since a 0.26.5 server can come back |
| 2 | Conflict check when a waiter starts: it ends at once when its conversation has listened on another board and never on the one the folder found | 1 | The only change that makes "a pointer was found and it is the wrong board" loud; verified silent in 0.26.5 | 30 / 50 | Low to medium: one refusal the first time a conversation starts a waiter on a second board without `--project` |
| 3 | The record on the page: info click, one-line hover, and a visible mark for the two abnormal states (Roy 1) | 1 | Answers "which conversation is this name"; the 12-16 13:32 incident | 55 / 40 | Low; page only |
| 4 | The waiter's first line names the board, flushed (Roy 2) | 1 | Cheap and true, but read only when the task ends or the skill adds a read | 12 / 25 | Low: one more stdout line before the wake lines |
| 5 | No pointer found: use the board the conversation has listened on (Roy 4) | 1 with row 2, else 2 | Two of the seven incidents; shares row 2's function; 0.26.5 already fails loudly here | 10 / 30 | Low: a command that failed now reaches a board and prints one line |
| 6 | Skill: what to do when the waiter ends with "No board here" or with the new exit code | 1 | Today's rule "any other error: start it again" repeats the failure | 8 skill lines | None |
| 7 | Tests: 12-16 13:32 as the reproduced incident, and mixed versions both ways (Roy 3) | 1 | The nearer-pointer test as written passes on a printed line, not on a reply being read | 0 / 60 | None |
| 8 | The Stop hook finds its board through the record | 2 | A conversation started outside the board's folder sends no turns today; D9 gives false marks without it | 10 / 30 | Low |
| 9 | The Stop hook checks that a waiter runs (`background_tasks`) | 2, after a scratch test | Covers the `/reload-plugins` and the restart incidents at the next turn end, with the hook that exists | 25 / 40 | Medium: a blocking Stop hook loops if `stop_hook_active` is mishandled |
| 10 | Resume and compact hook (Roy 6) | 2, after a scratch test | The incident happened; the hook gives a context line, and a wake only if `asyncRewake` works | 40 / 40 | Low: a new hook event |
| 11 | Start the installed version's server, not the waiter's own (R5) | 2, and before any wave that changes stored data | Verified: a connected waiter restarts an ended server from its own folder | 20 / 40 | Low |
| 12 | `closedAt` on the record (R17) | 2 | A closed tab is forgotten after 600 s or a server restart | 10 / 20 | Low |
| 13 | Closing a tab offers to move its cards (Roy 5) | 2, on its incident | No incident in the table; archiving is reversible | 55 / 50 | Low to medium: the new owner's waiter must wake |
| 14 | Missing-hook mark (D9) | 2, last | One incident; 0.26.5's header note already tells the person to reload | 45 / 40 | Low |
| 15 | Refuse a second name; guard a name taken during a wake (D2, D7) | Later | Wave 1 shows both; refusing needs moving cards first | 25 / 40 | Medium |
| 16 | Binding first (D11 A) | Later, and not as designed | Row 2 covers its incident class; binding redirects commands where row 2 refuses | 150 / 150 | High |
| 17 | Machine registry of sessions, `servers`, `open` (D12, D16, D17) | Later | Each board's own file and the boards registry already answer the lookup | 200 | Medium |
| 18 | Launcher, code record, install, pin (D14) | Later | 0.26.5 covers install; row 11 is the part that is a bug today | 300 | High |
| 19 | Instances (D16, D18) | Later | `RIVER_BOARD_HOME` and a scratch folder isolate a test board today | 250 | Medium |
| 20 | Sub-cards listed and raised (D5); sub number reuse (R25) | Later; R25 as its own small fix | No incident; R25 is about 6 lines and has nothing to do with sessions | 150; R25 6 / 15 | Low |
| 21 | Waiter restart during a turn (D8) | Later | No incident | 200 or more | High |
| 22 | Move and fork from a card, Sessions tab (D3, D4) | Later | No incident | 300 | Medium |

Wave 1 with rows 1 to 7 is about 150 lines of code, 8 skill lines and 255 lines of tests. Roy's three items alone
(rows 1, 3, 4, 7) are about 110 and 175.

## How this was checked

**By a run** (0.26.5 code from the worktree, two throwaway boards under `/private/tmp/claude-501/rb-consult` with
`RIVER_BOARD_HOME` inside it, a made-up conversation id; every process the run started was ended and the folder
removed; harness:
`/private/tmp/claude-501/-Users-sela-workspace-git-ops-indigo-platform/46404af5-193e-4b45-930d-47a14a8647d6/scratchpad/consult_run.py`):

| Case | Setup | Result |
|---|---|---|
| S | `board.py wait --session alpha` in a folder with no pointer in it or above it | Exit code 1 at once, stderr "No board here or in a parent folder. Open one with /board, or join one.", nothing written |
| W | Board "Outer" in `proj`, board "Inner" in `proj/sub`. The conversation's waiter listened on Outer once, ended, and was started again from `proj/sub/deeper` | The waiter connected to Inner, started Inner's server and data, printed nothing on stdout or stderr, and still ran after 3 s. Outer showed no listening session. Both boards' `claude_ids.json` held `alpha` with the same id afterwards |
| R | Inner's server ended with SIGTERM while that waiter was connected | The server answered again under another pid within seconds, started by the waiter, and `alpha` listened again |

**By reading**: every `file:line` below, at 0.26.5.

**From Claude Code's documentation** (fetched 2026-12-17 for round 1, quoted there): the id is new after `/clear`
and a fork and kept by `--resume`; a Stop hook's input holds `background_tasks`; after a compaction the first 5,000
tokens of each invoked skill are attached again; `claude --resume <session-id>` works from any directory.

**On this machine, counts only**: the boards registry holds 3 entries. One is a board with a pointer and a
`claude_ids.json`. One is a folder without a pointer. One names a folder that is gone. No `.claude/board.json`
exists in any folder above the projects or the worktree folders, and the live board's project ignores `.claude/` in
git (`.gitignore:189`).

**Not verified**:

- Which mechanism Roy's own incident had (section A.2).
- Whether any user keeps `.claude/board.json` tracked in git, or a board in a workspace root or the home folder.
- Whether the id survives a compaction (the note's open question 3).
- Whether a line printed by a running background command reaches the conversation without a read call.
- What `background_tasks` holds for a waiter; whether `asyncRewake` wakes a resumed, idle conversation.
- Whether a background task survives `/clear`, and why `/reload-plugins` ended a waiter once and not the next day.
- The unit tests were not run for this consultation.

## A. Binding by conversation, or the record only when no pointer is found

### A.1 Two classes of failure, and which one each proposal touches

| Class | What the command finds | 0.26.5 | Roy's step 4 | Binding first |
|---|---|---|---|---|
| S: no pointer | Nothing in the folder or above it | Refuses: exit 1, "No board here" (case S). The conversation is told | Fixes it | Fixes it |
| W: wrong pointer | A pointer, of a board that is not the conversation's | Connects without a word (case W). Replies on the right board wait unread | Not asked: a pointer was found | Fixes it |

0.26.2 turned class S from silent to loud: before it, the waiter took the current folder as the project and started
a server there (`2c91d2b`, 0.24.1), which is the 12-17 case. Since 0.26.2 `board_project` exits before anything is
started (`skills/board/board.py:1501-1511`). So Roy's step 4 improves a case that already fails loudly, and class W
is the one that still loses replies without anyone being told.

When a wrong pointer is found under 0.26.5 (`find_project`, `skills/board/board.py:1485-1498`, takes the nearest):

1. A second board opened on purpose in a subfolder of a project that has a board, and a conversation of the outer
   board whose shell is below it.
2. A pointer that git tracks. Every `git worktree add` then makes a copy, and a command in the worktree finds the
   copy, starts a server and writes an empty board there (`connect`, `skills/board/board.py:192-194`): the 12-17
   result under 0.26.5. Neither `SKILL.md` nor `README.md` says to keep the pointer out of git (no "gitignore" in
   either). Not seen on this machine.
3. A board higher up: in a workspace root, or in the home folder, which `find_project` includes (its ceiling is the
   home folder's parent, line 1491). It catches every folder below it that has no nearer pointer, sibling worktrees
   of other projects included. Before 0.26.2 a command there made a stray board; since 0.26.2 it climbs to that
   board without a word. Not seen on this machine.
4. A `joined` pointer in a subfolder that names another board.

In all four the skill confirms the wrong board to the conversation: "When `status` finds one, here or in a parent
folder, that is this session's board" (`skills/board/SKILL.md:63-67`).

Stray boards made by 0.24.1 and older do not capture: they have `.claude/board/` and no pointer, because no
`board.py` command writes a local pointer (the conversation writes it, `skills/board/SKILL.md:84`). The second
registry entry on this machine is such a folder.

### A.2 Roy's own incident has two readings

Roy: "my session's replies were lost the same way, (waiter sat on a board in a subfolder)".

| Reading | What happened | Evidence | State in 0.26.5 |
|---|---|---|---|
| a. Old code, no pointer in the subfolder | The waiter took the subfolder as the project and started a board there, as on 12-17 | 0.26.2 was committed the same day (e1ff9ae, 12-16 22:45 +0200) with the subject "find the board from a subfolder, refuse without one"; Roy says "lost the same way"; and he says the parent lookup "does not cover" the sibling worktree, which suggests it covers his own | Fixed: class S, and inside the project the parent lookup finds the board |
| b. A pointer in the subfolder | The nearest pointer was another board | The note's incident row: "The nearest pointer up from the shell's folder was the wrong board" | Open: class W, silent (case W) |

I could not tell which from the commits. It decides how strong the case for row 2 is: under b there is an incident
of class W and nothing in Roy's wave 1 or 2 prevents it; under a there is none yet, and row 2 rests on the four
situations of A.1. One question to Roy settles it: did the subfolder hold a `.claude/board.json` before his waiter
started there, and which version ran?

### A.3 Scenarios

"Recommended" is rows 2 and 5 of the table: the folder decides, the record can stop a waiter, and the record is
used when no pointer is found.

| # | Scenario | 0.26.5 | With Roy's step 4 | Binding first | Recommended |
|---|---|---|---|---|---|
| 1 | Roy's incident, reading a | Fixed by 0.26.2 | Same | Same | Same |
| 2 | Roy's incident, reading b: a nearer pointer | Waiter connects to the nearer board, says nothing (case W) | Same: the lookup is not asked | Goes to the bound board | Waiter ends at once and names both boards |
| 3 | 12-17: shell in a sibling worktree, no pointer | Exit 1, "No board here" (case S) | Reaches the board, one printed line | Reaches the board | Reaches the board, one printed line |
| 4 | 12-17 with a copied pointer, or a board higher up | Starts or joins the wrong board, says nothing | Same | Goes to the bound board | Waiter ends at once and names both boards |
| 5 | `/clear` | New id. Folder rule | Folder rule: the new id is in no record | Folder rule: not bound | Folder rule |
| 6 | Fork | New id. Folder rule; the parent's name is refused while the parent listens (exit 3) | Same | Same, and the fork message needs a bind line (note §2.4) | Same as 0.26.5 |
| 7 | Resume, conversation started in the board's folder | Works | Works | Works | Works |
| 8 | Resume, conversation started in a sibling worktree | "No board here" at every start | Reaches the board | Reaches the board | Reaches the board |
| 9 | Compaction | Works. If the id changes (not verified), nothing depends on it | Falls back to the folder rule if the id changed | Same | Same |
| 10 | Sub-agent in a worktree of its own (it carries the parent's id, checked in round 1) | "No board here" | Reaches the parent's board | Reaches the parent's board | Reaches the parent's board |
| 11 | Sub-agent or conversation that tries a change on a scratch board, registry not separated | Scratch board: right | Scratch board: right | The command goes to the bound live board: wrong, and silent | Commands go to the scratch board with one note; a waiter is refused once |
| 12 | The board's folder or pointer is deleted | "No board here" | The lookup skips an entry without a pointer: "No board here" | A binding file outlives the board; needs D11 A's removal rule | Same as step 4 |
| 13 | Two conversations in one folder | Right board. The name comes from the conversation's memory; without `--session` it acts as the home session | Same | Same; the id could give the name | Same; the lookup could default `--session` (not in the smallest form) |
| 14 | A deliberate move to another board | `cd` there, `/board` | Same | The binding must be moved: `bind`, a question, the waiter ends when it moved (D11 A; R8 of round 1) | The first waiter there is refused once, with the command to use; none after that |
| 15 | One conversation that serves two boards on purpose | By folder | Same | Not expressible with one binding | It has listened on both, so the folder decides; a drift between those two is not caught |
| 16 | The first waiter a conversation ever starts lands on a wrong board | Silent | Silent | Silent: the first join uses the folder | Silent |

### A.4 Judgement

Binding first is more robust than step 4 in scenarios 2 and 4, equal in 1, 3, 5 to 10, 12, 13 and 16, and worse in
11, 14 and 15. Its gain is class W. Its cost is that it changes what every command does: a command run in a folder
with a board goes somewhere else because of a file the conversation does not see. Scenario 11 is the person's own
practice (the note's "Build and test": a throwaway board in a scratch folder), and with binding first a test write
reaches the live board whenever `RIVER_BOARD_HOME` is forgotten. That is the same kind of failure as the ones this
effort is about, a command on a board the conversation did not mean, in the other direction.

The record used only to refuse gets scenarios 2 and 4 without that cost. A refusal cannot send anything to a wrong
board. It hands the choice to the conversation, which is told both boards and both commands. Ending the waiter is
also the only signal that reaches a conversation from a background command without it asking (case W: the running
waiter printed nothing, and anything it prints stays in the task's output until the task ends or is read).

Neither form covers scenario 16, and no id-based rule can: a conversation that never listened anywhere is in no
record. The first line (row 4) and the page's "not listening" mark are what is left there.

### A.5 The smallest form

It needs nothing new on disk. Each board already keeps name to conversation id in
`.claude/board/claude_ids.json` (`skills/board/board_server.py:399`, written at `560-566` when a waiter connects),
and `~/.claude/river-board/boards/` already lists the boards (`skills/board/board_server.py:936-947`). `board.py`
already reads other boards' pointers and server files from that registry without starting them (`list_boards`,
`skills/board/board.py:310-332`).

1. One function, `recorded_boards(claude_id)`: for each registry entry whose folder still has a local pointer, read
   that board's `claude_ids.json` and return (folder, name) where the id matches. No server is started and no
   request is made. An unreadable entry is skipped, as `list_boards` does (lines 317-320 and 325-328). About 14 lines.
2. Conflict check, in `wait` before the first `connect`, only without `--project`
   (`skills/board/board.py:720-723`): when the conversation's id is recorded on at least one board and not on the
   board the folder found, print and exit with a new code 5:
   "This conversation is `<name>` on `<title>` (`<folder>`) and has never listened on `<title>` (`<folder>`), the
   board found from this folder. To listen on its own board: `board.py wait --project <that folder> --session <name>`.
   To join this one: `board.py wait --project <this folder> --session <name>`."
   The check must come before the connect: the connect itself records the id on the wrong board (case W: both
   boards held it afterwards), and from then on the two boards look alike. About 12 lines.
3. Fallback, in `board_project` when no pointer is found (`skills/board/board.py:1508-1510`): exactly one recorded
   board, use it and print "No board here or above: using `<title>` (`<folder>`), where this conversation is
   `<name>`" on stderr; several, exit with the list and ask for `--project`. This is Roy's step 4. About 10 lines.
4. One stderr line from `status` in the conflict case, since `status` is the command the skill runs first and
   believes (`skills/board/SKILL.md:63-67`). About 4 lines.
5. Skill, in "Wake-up": exit code 5 and "No board here" are not errors to retry; run the printed command. Today
   the rule is "If it ends with any other error, say so once in the chat and start it again"
   (`skills/board/SKILL.md:157-158`), which starts the same waiter in the same folder again.

What it does not do: it never picks a board when the folder found one, it does not check a command given
`--project`, and it does not check a conversation whose id is on no board (new, cleared, forked).

A zero-code variant I considered and do not recommend: the skill says "always start the waiter with
`--project <board folder>`". It depends on the conversation remembering the folder, and on 12-17 the same
conversation used `cd <project>;` for a write and no `cd` for the waiter 13 seconds later (the note's steps 1 and
3).

### A.6 What it costs

Code: about 40 lines in `board.py` for steps 1 to 4, 8 skill lines, about 80 lines of tests (the W case ends with
code 5 and connects to nothing; `--project` to either board passes; a conversation recorded on both passes; no id
passes; the S case reaches the one recorded board; two recorded boards and no pointer lists both).

Changed behaviour for existing users:

| Who | Today | With the change |
|---|---|---|
| A conversation with one board, started in its folder | Works | The same; one read of a few small files per waiter start |
| A conversation whose shell is in a sibling folder with no pointer | "No board here", exit 1 | The command reaches its board and prints one line |
| A conversation that opens or joins a second board | The waiter starts | The first waiter there ends with code 5 and the two commands; with `--project` it starts, and no later start is refused |
| A conversation with no id in its shell, or a new id | Folder rule | The same |
| A person who relied on a waiter following whatever board the shell's folder has | It did | It does after the first `--project` start on each board |

Limits, stated plainly: after one connect to a wrong board (before this change, or through `--project`) the
conversation is recorded on both and is not checked between them; `claude_ids.json` keeps one id per name, so a
name taken over by another conversation drops the first conversation from the record; the id is whatever the
waiter sent (`claude_session`, `skills/board/board.py:678-680`), as today.

### A.7 Wave

Wave 1, rows 2 and 5 together. The argument:

- Wave 1 as written "does not change how a command finds its board". Against class W its only effect is the first
  line, and the first line reaches the conversation only if the skill adds a read of the task's output after every
  waiter start: one more tool call per wake, for every user, kept only as long as the rule is remembered. Row 2
  replaces that rule by a check that runs once per waiter start.
- Roy's bar is "a test that reproduces one of your six incidents and passes with the change". The nearer-pointer
  test in the note passes when a line is printed while the reply still goes unread. With row 2 the test can assert
  the outcome: the waiter does not stay on the wrong board.
- It rests on files that exist, so it does not depend on the format of the wave 1 record or on the note's open
  question 1.
- Once the function exists, step 4 is 10 lines. Leaving it for wave 2 saves almost nothing.

If Roy keeps wave 1 to his three items, the order I would ask for is: rows 2 and 5 together as the first step of
wave 2, not row 5 alone; and wave 1's test should then not present the nearer-pointer case as fixed. If only one of
the two can go in, take row 2: row 5's case already fails loudly.

Full binding first stays in "later", and I would re-open its design before building it: scenario 11 has to refuse
or ask, not redirect.

## B. Wave for each item

### B.1 Roy's "next" list

**4. A session in a sibling worktree finds its board through the record: wave 1 with row 2, otherwise wave 2.**
Two of the seven incidents are this case (12-16 16:09, 12-17 09:50). Under 0.26.5 the result is a refusal the
conversation sees (case S), so nothing is lost by waiting except a failed start and a `cd`. The reason to take it
early is only that it is 10 lines on row 2's function. Use "exactly one recorded board", not "newest last seen": it
needs no time field and cannot pick between two boards by guessing. Against "keep the board small": no new file, no
new command, one function shared with row 2.

**5. Closing a tab offers to move its cards: wave 2, when its incident arrives.** There is no such incident among
the seven, and archiving is reversible ("Bring back to the board", `skills/board/board.html:3268-3272`). The page
part is small (`closeSessionTab`, `skills/board/board.html:3283-3292`, archives in one batch; a move is the same
batch with `owner`). The part that needs care is waking the new owner: a waiter wakes on an unread reply or a due
card of a card it owns (`skills/board/SKILL.md:136-138`), so a moved card with nothing unread wakes nobody. Round
1's R24 (an item of kind `moved`) still applies.

**6. The resume hook: wave 2, after a ten-minute scratch test.** The incident happened (12-16, a VS Code restart
ended every waiter). `source: resume` is documented. What a `SessionStart` hook certainly gives is a line in the
resumed conversation's context; the conversation acts on it at its next turn, which is also when it would have been
asked. So the hook removes "does not know its board and name after a resume" and not "deaf until the person
types", unless `asyncRewake` wakes an idle conversation there (documented for async hooks, not tried). If the test
shows no wake, row 9 gives more for less and this item can move to later.

### B.2 Roy's "not now" list

| Item | Wave | Judgement |
|---|---|---|
| Instances | Later | Agree. `RIVER_BOARD_HOME` and a scratch folder already isolate a test board: this consultation's run used two such boards with their own registry and touched nothing else. No incident needs more |
| Machine registry | Later, possibly never | Agree. The lookup it was for works from each board's own file and the existing boards registry (A.5). A per-board file also disappears with its board, so scenario 12 needs no cleanup rule |
| Launcher and `board.py install` | Later | Agree. 0.26.5 covers install and tells the person when a newer version is installed (`skills/board/board.html:2490-2496`). The one part that is a bug today is row 11 |
| Binding by session in place of pointers | Later, redesigned | Section A. Row 2 covers its incident class |
| Topic cards | Later | Agree. 0.26.4 settled the word. R25 is separate (B.3) |
| The waiter restart during a turn | Later | Agree. No incident; it changes how a turn runs |
| Fork and the Sessions tab | Later | Agree. No incident |

### B.3 Bugs in today's code, from round 1 and from this pass

**Row 6. The skill restarts a waiter that refused: wave 1.** `skills/board/SKILL.md:157-158` says that any error
other than exit 2 means "say so once in the chat and start it again". In the 12-17 situation under 0.26.5 the
waiter ends with exit 1 and "No board here" (case S), and that rule starts it again in the same folder. The fix is
skill text. It belongs in wave 1 with or without row 2, because 0.26.2 introduced the refusal and nothing tells the
conversation what to do with it. Against "keep the board small": no code.

**Row 8. The Stop hook does not find the board that `board.py` finds: wave 2.** The hook takes
`CLAUDE_PROJECT_DIR` as it is and looks for a pointer in that folder only (`skills/board/board_hooks.py:123-132`,
`140`). `find_project`'s own comment says this is deliberate, so that sessions below a board that are not on it do
not feed it (`skills/board/board.py:1489-1490`). The effect is that a conversation started in a subfolder or in a
sibling worktree, working on the board through `board.py`, sends no turn text at all. The record removes the reason
for the limit: the hook has `session_id`, and "post when this id holds a name on the board" lets in exactly the
conversations that are on the board. About 10 lines with row 2's function. It must come before row 14, or D9's
mark fires for every such conversation (round 1's R15).

**Row 9. A conversation that believes it listens: wave 2, after a scratch test.** Two of the seven incidents are a
waiter that ended while the conversation went on (`/reload-plugins` and the VS Code restart). 0.26.5 now asks every user to "type /reload-plugins in your sessions" at each update
(`skills/board/board.html:2494`), which is the action that ended a waiter on 12-16. The Stop hook already runs at
every turn end, and its input lists the conversation's background tasks. A hook that finds no `board.py wait` among
them, for a conversation the record knows, can tell the conversation to start one. It covers more incidents than
the resume hook and needs no new hook event. Two things to try first in a scratch project: what `background_tasks`
holds for the waiter, and that honouring `stop_hook_active` prevents a loop. Against "keep the board small": about
25 lines in a file that exists, for two of the seven incidents.

**Row 11. An old waiter restarts the board's server from its own folder (R5): wave 2, and before any wave that
changes a stored file.** Verified (case R): when the server ends, a connected waiter starts it again after 2
seconds (`skills/board/board.py:739-745`), from the folder its own code is in (`HERE / "board_server.py"`, line
194). A waiter lives as long as its conversation, so after an update the board's server can come back on the
version of the oldest conversation still listening, until a command from a current conversation replaces it (lines
188-191). I place it in wave 2 and not wave 1 because it needs the server to end while a waiter is connected (a
crash or a kill; an idle stop does not happen while a stream is open, `skills/board/board_server.py:578-583`,
`620`), and because 0.26.5's header note shows the state to the person. The condition is that wave 1 does not
replace `claude_ids.json` (C.1). The fix is to start the installed version's server, which 0.26.5 already knows how
to find (`installed_version`, `skills/board/board_server.py:368`).

**Row 12. A closed tab is forgotten (R17): wave 2.** The mark that ends a closed session's next waiter lasts 600
seconds and lives in memory (`skills/board/board_server.py:58`, `585-597`). After that, or after a server restart,
the session's waiter connects and listens again, with its cards in the archive. Nothing is lost; the tab the person
closed comes back. With the record it is one field.

**Row 15. A name can be taken while its holder handles a reply: later, shown in wave 1.** By reading, not run: the
server refuses a second waiter under a name only while the first is connected
(`skills/board/board_server.py:558-559`). A waiter ends at every wake, so for as long as the holder handles its
replies the name is free. Another conversation that starts a waiter under that name in that gap gets it, and the
holder's restart is the one refused: exit 3 after 15 seconds (`skills/board/board.py:726-732`), after which the
skill tells it to stop and ask for another name (`skills/board/SKILL.md:159-160`). This is the mechanism behind
12-16 13:32. The wave 1 record makes it visible ("now `<id>`, was `<id>`"). Refusing it is D2's rule and needs the
move of cards, so later; but see C.3 on where wave 1 shows it.

**Compaction and the skill's length: with row 10.** After a compaction Claude Code attaches the first 5,000 tokens
of an invoked skill. `SKILL.md` is 68,158 bytes; "Wake-up" is at bytes 11,703 to 16,015 and "Several sessions on
one board" starts at 62,752. At about four bytes per token (an estimate, no tokenizer was run) the first 20,000
bytes survive, so the waiter rules do and the session rules do not. The board's own Compact button triggers this.
The compact matcher of row 10 is the place to say "read the board skill again". For wave 1 it means: any new
waiter rule goes into "Wake-up", not into a later section.

**R25, sub number reuse: its own small fix, any time.** `new_child_card` stores `lastSub` only for a recurring
parent (`skills/board/board.py:1070-1072`, `1080`), so under a plain parent a deleted highest child's number is
given out again, against the function's own comment. Unrelated to sessions; it should not ride in these waves.

**Dropped since round 1**: R10 (the empty-board exit loop) no longer applies; D15 removed that exit.

## C. Roy's wave 1: what is risky or underspecified

### C.1 Replacing `claude_ids.json` (the note's open question 1)

Keep it and write the record beside it. Case R shows that a conversation still on 0.26.5 can bring a 0.26.5 server
back. That server reads and writes `claude_ids.json` (`skills/board/board_server.py:399-405`, `560-566`) and the
meters read from it (`727`). If wave 1 moves the data into a new file, each such restart starts with no ids and
leaves the new file stale without anyone seeing it. Keeping the old file costs about 8 lines that would otherwise
be deleted, keeps the meters untouched, and keeps rows 2 and 5 working on boards whose server is still 0.26.5.
Remove it in a later release, after row 11.

### C.2 Where the record lives and who writes it

- **A file beside the data, written whole by the server under its lock**, like `claude_ids.json` (temp file and
  replace, `skills/board/board_server.py:562-565`). Rows 2, 5 and 8 read it from other processes while the server
  is down, so it cannot live only in memory or only behind an endpoint.
- **"Sent to the page, left out of snapshots and the read-only copy" is a kind of data the server does not have
  yet.** A snapshot collection is served, streamed, snapshotted and mirrored (`skills/board/snapshot.py:17`,
  `skills/board/board_server.py:572`, `733-735`); a private collection is none of these (`49`). The smallest way
  is to add the records to the `listening` event (`skills/board/board_server.py:599-600`). It already goes to
  every page when a waiter connects or leaves, which is when the record changes; a 0.26.5 page ignores the extra
  key; and the snapshot and the mirror read collections, so they stay clean without a rule. The note's D1 test
  (snapshot and mirror hold no record) still belongs.
- **Validate the id.** The server stores `claude_session` as sent (`skills/board/board_server.py:717`, `560-561`).
  The hook already checks its id against `^[A-Za-z0-9-]{1,100}$` (`skills/board/board_hooks.py:29`). Wave 1 puts
  the id into a `claude --resume <id>` line for the person to copy into a shell, so the server should refuse an id
  outside that pattern before it is ever shown.
- **"Folder" is the folder the waiter was started in, not the conversation's folder.** The waiter knows only its
  own current folder; `CLAUDE_PROJECT_DIR` is not set in a shell (checked in round 1). For a waiter started as the
  skill says it is the board's folder, so the field carries news only when the shell drifted. Label it "waiter
  started in". The conversation's own folder can come later from the hook (row 8), which has `cwd`. The resume
  command does not need it: `claude --resume <session-id>` works from any directory (documented).
- **A 0.26.5 waiter sends no folder**, so the field is optional, and a new waiter's extra query parameter is
  ignored by a 0.26.5 server (it reads named keys only, `skills/board/board_server.py:716-717`).
- **"Last seen" needs a definition.** A waiter connects and leaves at every wake. Store the last connect and the
  last leave (`open_stream` and `close_stream`, `skills/board/board_server.py:552`, `578`); the page then shows
  "listening since" or "left at". A side gain: the page's "not listening" clock starts again at every page load
  (`pageOpenedAt`, `skills/board/board.html:606`, `624`), and with the leave time from the server it would not.
- **Keyed by name while one conversation may hold two names** (D2 is later): two records with one id. That is what
  wave 1 is meant to show. A lookup by id must cope with two names on one board.
- **Expiry (open question 2): none in wave 1.** Ids do not repeat, so an old record is never wrong, only old. Drop
  a record when its tab is closed (row 12).

### C.3 Hover and info click (Roy's question)

Use the info click as the way in, and the hover as a one-line summary of the same.

- **A board with one session shows no chip and no tab.** The owner chip is drawn only when the board knows two or
  more sessions (`skills/board/board.html:2206`) and the tab row is hidden below two
  (`skills/board/board.html:3162`). On such a board, which is the common case, wave 1 as written shows nothing.
  The header's listening chip exists on every board (`skills/board/board.html:476`): put the home session's record
  there.
- **The chip's `title` is taken twice already**: the session name when a label is set, then overwritten by the
  "not listening" text (`skills/board/board.html:3205-3206`). A third writer has to compose one line, not replace
  it. A `title` tooltip also does not appear on touch and cannot be reached by keyboard, which is the reason for
  the click.
- **The two abnormal states should be visible without hovering**: one conversation holds two names, and the
  conversation behind a name changed while the previous one was seen minutes ago (B.3, row 15). They are the 12-16
  13:32 incident, the one wave 1 is about. A small mark on the chip and tab, like the "not listening" mark
  (`skills/board/board.html:3168`), with the detail behind the click.
- **A tab already holds a pencil and a close button** (`skills/board/board.html:3212`, `3260`), and a click on the
  tab chooses it. The info mark is a third control inside it; the inline question of the close button
  (`closeTabAsk`, `skills/board/board.html:3274`) is the pattern to reuse.
- **Content**: the id shortened, with the full id in the resume line to copy; "waiter started in"; listening since
  or left at; the previous id and when it changed. The page then shows a local folder path; the read-only copy
  must not (C.2's test).

### C.4 The waiter's first line

- **Who reads it.** Case W: a running waiter's output is not delivered. The line is read at the first wake, which
  on a wrong board does not come, or when the skill adds a read after each start. Row 2 is what makes the wrong
  board end the waiter; the first line is then information for the right board and for scenario 16.
- **It must be flushed.** The waiter's stdout is not a terminal, so Python buffers it until the process ends. The
  line needs `flush=True`, and its test has to read the output while the waiter still runs; a test that reads it
  after the end passes without the flush.
- **"No card of yours here" is wrong in both directions.** A session that has just joined has no card yet
  (`skills/board/SKILL.md:79`), nor has the home session of a new board. And a waiter captured under the home name
  counts every card without an owner as its own (`owns`, `skills/board/board.py:358-360`), so on a wrong board it
  can read "5 open cards of yours". The fact that separates the cases is the record: "first time this conversation
  listens on this board" against "listening here since `<date>`". Say that, and keep the card count as plain
  information.
- **Wording when the id is missing** (a shell without `CLAUDE_CODE_SESSION_ID`): the board and the name only.

### C.5 Which incident the test reproduces

- Roy's bar names "one of your six incidents". The note picks Roy's own case, which is not one of the six, whose
  mechanism is not confirmed (A.2), and whose test passes on output.
- The one of the six that wave 1 as written does fix is 12-16 13:32: one conversation ends up holding two names
  and nothing shows it. Test: two waiters connect with one id under two names; the record of each names the other,
  and the page marks both (a page test under node). It fails on 0.26.5 and passes with the change.
- With rows 2 and 5: the W case ends with code 5 and reaches no board, and the 12-17 case (a write from the
  board's folder, then `wait` from a sibling folder with no pointer) reaches the board. Both assert where the
  waiter ends up.
- Mixed versions, as the note's "Build and test" says, with the expected results written down: a 0.26.5 `board.py`
  against the new server gives a record without the folder; the new `board.py` against a 0.26.5 server waits as
  before and rows 2 and 5 still work from `claude_ids.json`.

### C.6 Smaller points

- The registry on this machine has two dead entries out of three. Any lookup over it must skip an entry without a
  pointer and must not remove it during a `wait` (`list_boards` removes such entries, line 327; a waiter should
  only read).
- The id is sent by the waiter and not checked against anything. Any process that holds the board's token can
  claim a name and an id, as today. Rows 2 and 5 add no new trust: they read files in folders the user's own
  registry lists.
- Wave 1 adds a skill rule only if row 2 is left out (read the first line). If so, put it in "Wake-up" (B.3,
  compaction).

## Choices for Roy and the person

Each lists its effect on the W case: a conversation that listened on Outer starts its waiter below Inner's pointer.

| # | Choice | Options and their effect | Recommended |
|---|---|---|---|
| 1 | Roy's incident | Ask Roy whether the subfolder held a pointer. Yes: class W has an incident. No: 0.26.2 fixed it and the note's row should say so | Ask |
| 2 | The conflict check (row 2) | A: in wave 1; the waiter ends with code 5 and both commands. B: first step of wave 2 together with row 5; until then the waiter stays on Inner and prints one line. C: not built; the skill reads the first line after every start | A |
| 3 | `claude_ids.json` | A: kept beside the record; a 0.26.5 server that comes back still works. B: replaced; fewer lines, and each such restart loses the ids | A |
| 4 | Where the detail shows | A: info click, with a one-line hover and a visible mark for the two abnormal states. B: hover only | A |
| 5 | The reproduced incident | A: 12-16 13:32 (two names, one conversation), plus the W and 12-17 cases if rows 2 and 5 are in. B: the nearer-pointer case asserted on the printed line | A |
