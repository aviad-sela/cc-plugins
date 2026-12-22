# Session-aware river board

Status: wave 1 merged 12-21 as 0.38.0 (PR 10 to roy651/cc-plugins); wave 2's timing is ruled and its seven questions are open, in the first section below. It describes river-board 0.35.3 (the W9 branch at aecf87c, with
Roy's main 663b4c1); every `file:line` is at that commit, under `plugins/river-board/skills/board/`. The code evidence
is in `research/roy-0.33.0-0.34.0.md` and `research/roy-0.34.1-0.35.3.md`; the rulings are in `review/design-review-1.md`; the runs on throwaway boards behind
cases S, W and R are in `review/consult-waves.md`. Roy's 0.35.4 (a71c2a5, merged as fe1f8cf) was checked and changes
nothing here: it adds phone notes on any card and makes some test waits configurable; the `file:line` references
stay at aecf87c.

How to read it: Part 1 is the board as it works today, for both agents, the two ways a command misses its board, and
the incidents of 16 and 17 December. Part 2 is the target: the objectives, what 0.35.3 lacks for each, the principles
the design follows, the concepts and the lifecycle. Part 3 is the waves: small pull requests, each later one brought
in by an incident it fixes. Part 4 lists every decision. Each decision starts from a situation that happened or can
happen, then the options with their cost, the recommendation, and Roy's position.

The wave 1 rulings of 12-21 are in Part 0, one row per decision with its options, the recommendation and the ruling.
The person ruled every decision as recommended. One question goes to Roy first: did his subfolder hold a pointer?

# Wave 2: what you decide, in one read

**Wave 1 (merged, 0.38.0)** made each conversation visible. The board keeps one record per conversation. A waiter's
first line says which board it listens on. A command on the wrong board is refused, and `board.py sessions` lists
every conversation with its resume command.

**Wave 2** closes the ways a conversation still loses the board without anyone noticing. Each change below comes from
something that happened.

| Change | What goes wrong today | What wave 2 does |
|---|---|---|
| 2a | A conversation's shell sits in a sibling worktree, a folder with no board (case S in 1.5). At turn end the Stop hook looks for a board from that folder, finds none, and the turn is not reported: its card never shows "working". | The hook finds the board through the conversation's record. |
| 2b | A waiter ends (for example at a server restart) and its conversation keeps working. Your replies wait unread until you notice. | At turn end the Stop hook checks that a waiter is among the conversation's background tasks. If not, it tells Claude once to start it. |
| 2c | VS Code restarts and restores five tabs. Each conversation comes back without its waiter, and nothing happens until you type in each one. | On resume, the start hook gives Claude the board line ("you are session N on board X; start the waiter with ..."). |
| 2d | You update to a new version while an old waiter still runs. The server stops, the old waiter starts it again on the old code, and the next new command replaces it. | A restarted server runs the newer code. |
| 2g | A conversation whose plugin hooks do not run never reports its turns, and the board cannot tell. | The page marks it on its session chip. |

## The seven questions

Answer "All recommended", or name a change, for example "Q3 B".

| # | Question | Example | A | B | Recommended |
|---|---|---|---|---|---|
| 2d | Which code starts when a waiter brings the server back? | Your waiter from 0.38.0 still runs after you install 0.39.0. | The newer of the waiter's own copy and the installed copy: 0.39.0 starts. | Always the installed copy. A development checkout newer than the install would then restart the server on every command. | A |
| Q1 | Who runs the test that 2b depends on? 2b assumes Claude Code's Stop hook receives the background tasks; that is documented but nobody has seen it. | One logging Stop hook in a scratch folder, two short runs. | The builder runs it now with `claude -p` (a few cents); you repeat it in VS Code before the PR. The build is not held up. | You run it first; the build waits for you. | A |
| Q2 | 2c: the board line only, or also a wake? The wake would make a restored tab start its waiter before you type; it is documented but untried. | VS Code restores five tabs at 09:00 and you type at 09:30. | Build the line now: each tab starts its waiter at your first message. Add the wake only if your 5-minute test shows it works. | Build both now, even if the wake does nothing or wakes every restored tab and spends turns. | A |
| Q3 | 2b: which conversations are told to restart their waiter? | Say you closed the `genai-ingest` tab on the page and its cards were archived. | Only a session that owns an open card, and the home session. `genai-ingest` is left alone. | Any conversation that ever ran a waiter. `genai-ingest` is told to restart and its tab comes back. | A |
| Q4 | 2a: a folder with its own board, used by a conversation that listens on another board. | `river-board-mgmt` listens on the Indigo board and runs commands in a folder that has its own board. | The hook reports to the folder's board, as today. Commands there already stop with exit 5 (wave 1). | The hook reports to the conversation's board, and the folder's board stops seeing turns made in it. | A |
| Q5 | 2g: when does the "no hooks" mark show? | A waiter starts at 16:00 in a conversation still in its first long turn at 16:12. | After 10 minutes with a running waiter and no hook seen. That conversation is marked by mistake until its turn ends. | Only after the waiter has reconnected once, which proves a turn ended. No wrong mark, but a broken conversation shows only after its first reply. | A |
| Q6 | 2b: which background task counts as a waiter? | `python3 .../board.py wait --session river-board-mgmt`, or `cd ... && python3 board.py --project . wait --session alt`. | Any command with `board.py` followed by `wait`: both count. | Only `board.py wait --session N`: the second is missed, and that session is told every turn to start a waiter it already has. | A |

**Your part, only with Q2 A** (about 5 minutes, any time before wave 2's PR): in a throwaway folder with two
logging hooks, restart VS Code with the tab restored and type nothing; then resume with `claude --resume <id>`; then
`/compact`. The steps are in `briefs/build-wave2.md`.

What wave 2 leaves for later: 2e (the record keeps when a tab was closed) and 2f (move a closed tab's cards) wait for
their incident, as ruled 12-21. Part 3 has the steps and Part 4 the full decisions (D21, D22, D10, D23, D9).

# Part 0. Wave 1: ruled 12-21

| Decision | Question | Options | Recommended | Ruled 12-21 |
|---|---|---|---|---|
| [Objectives](#2-1-objectives-confirmed-12-21) | Are O1 to O6 the goals of this design? | Confirmed; or changes needed | Confirmed | Confirmed |
| [D15](#d15) | A command's folder finds a board that is not its conversation's (case W): what happens? | A: the waiter's first line names the board (Roy's wave 1). B: the check: the command ends with exit 5 and names both boards and both commands. C: binding first: the conversation id decides for every command | B, with A's first line kept | B, with A's first line kept |
| [D15 scope](#d15) | Where does the check run? | A: every command, in `board_project` beside D11. B: the waiter only | A | A |
| [D11](#d11) | No pointer in the folder or above (case S): what happens? | A: refuse, as today. B: use the one board the conversation is recorded on; with several, list them. C: binding first | B, in wave 1 with D15 B | B |
| [D1](#d1) | How does anyone see which conversation is behind a session name, for both agents? | A: one record per conversation id, beside `claude_ids.json`. B: the record in place of `claude_ids.json`. C: the conversation id replaces the name as card owner | A, with the info click and hover | A, with the info click and hover |
| [D1 sub-question](#d1) | Which "not listening" rule do the page and `doctor` share? | A: `doctor`'s: a waiter heard in the last 5 minutes is between replies. B: the page's: 1 minute without a waiter, 10 while the session has a running card or a reply not closed | B | B |
| [D19](#d19) | What does the conversation do when a command refuses? | A: add the rule: exit 1 "No board here" and exit 5 are not retried. B: leave it | A | A |
| [D20](#d20) | Which incident does the wave 1 test reproduce? | A: 12-16 13:32, two names on one conversation. B: the nearer-pointer case, asserted on the printed line | A | A |
| [D24](#d24) | After a restart, what does wave 1 give the person to bring the sessions back? | A: wave 1 as planned. B: also a sessions list (home session first) and "Move to session" on the card. C: B and the board line at start now | B | B, with D3's card action in wave 1 |

Each row's full text is in Part 4, "Wave 1 decisions".

# Part 1. Today (river-board 0.35.3)

## 1.0 The concepts in plain words

The picture, one line each:

- **Project folder:** where the board lives. Its pointer, `.claude/board.json`, has `mode: local`, a title and the
  home session's name. Another folder can join a board: its pointer has `mode: joined` and names the board's folder
  (`board.py:379`, `:440`). So one board can serve several folders.
- **Board:** a small file database in `<project>/.claude/board/`, one per project folder.
- **Server:** one process per board. It holds `server.lock` for its whole life (`board_server.py:1269`);
  `server.json` holds its pid, port and token. It is the only writer, serves the page, and tells the waiters that
  something changed. Two boards means two servers.
- **Session:** a name that owns cards.
- **Conversation:** one agent chat, known by its id. It holds a session by running that name's waiter.
- **Card:** a work stream. Its asks and decisions are items; its chat lines are talk.

**Collections.** A collection is a folder under `.claude/board/data/`, like a table; each JSON file in it is a
document, like a row. The snapshot collections and the two private ones are listed at `board_server.py:55`.

| Collection | What it holds | Documents on the operator's board, 12-21 |
|---|---|---|
| `streams` | cards | 40 |
| `items` | asks, decisions, notes and replies on cards | 324 |
| `talk` | the chat lines of cards | 904 |
| `reads` | when the person last pressed Mark read, one per card | 31 |
| `pins` | text the person pinned from a card or its talk | 20 |
| `meta` | board settings | 2 |
| `log` | events that belong to no card: a title change, a restore | 1 |
| `turns` | the text of each turn, for a card's Full text; private | 225 |
| `explains` | Explain answers; private | 3 |

**How the pieces are linked.**

| Relation | Today | Written in | By |
|---|---|---|---|
| folder → board | the nearest pointer up from the folder; a joined pointer names another folder's board | `.claude/board.json` | the conversation that opens or joins the board |
| board → server | 1:1 | `.claude/board/server.lock`, `server.json` | the server |
| board → sessions | the names that own cards; the home session is the pointer's name | `.claude/board.json` (home); `owner` on cards | the conversation; the person |
| session → cards | `owner` = the session name | `data/streams/<id>.json` | a session or the person |
| card → items and talk | `stream` = the card's id | `data/items/<id>.json`, `data/talk/<id>.json` | a session or the person |
| session → conversation | one conversation at a time per name; a second waiter is refused (exit 3) | `.claude/board/claude_ids.json` | the server, when a waiter connects |
| conversation → sightings | start, prompt and stop times per conversation id | `.claude/board/hooks_seen.json` | the server, from the hooks |
| boards registry | a list of the boards on the machine, nothing more | `~/.claude/river-board/boards/<hash>.json` | the server, at every start |
| wave 1 adds: conversation → record | one record per conversation id: name, agent, folder, sightings, waiter (D1 A) | a file beside the board's data | the server, from the hooks and the waiter |

Five clarifications:

- The server stores the links and decides nothing.
- The waiter does the routing: the waiter of name X wakes only for replies on X's cards.
- One server per board (D13 A). The registry is a list, not a server.
- One waiter per name. A wake carries all the replies waiting for that name, and the conversation handles them in its
  turn, in order. Sub-agents are invisible to the board. The waiter is started again before the conversation acts.
- One name per conversation (D2, re-confirmed 12-21): a conversation working on several areas uses one name with
  several cards, and moves cards with D3.

## 1.1 The concepts today

| Concept | What it is | Identity | Made by | Lives in | Ends when |
|---|---|---|---|---|---|
| Project folder | A folder that holds a board's pointer | its path | the person, when they open a board there | the disk | the person deletes the pointer |
| Pointer | `.claude/board.json`: `mode` (`local` or `joined`), title, the folder's session name (the home session) | the file | the conversation, by hand, at "Open a board" (no `board.py` command writes it) | the project folder | deleted by hand |
| Board | The data: one folder per collection under `.claude/board/data/` (`streams` for cards, `items`, `talk`, `meta` and the rest, 1.0), one JSON file per document: `data/<collection>/<id>.json` | its project folder | the server, at the first write | the project folder | the folder goes |
| Server | `board_server.py`: serves the page, the only writer, sends one event stream | port, pid and token in `.claude/board/server.json`; `server.lock` keeps it to one | any `board.py` command, when none answers | a process | 30 minutes with no page and no waiter (`board_server.py:1210`); replaced by a newer `board.py` |
| Registry | `~/.claude/river-board/boards/<hash>.json`: folder, title, home session, start time | a hash of the folder | the server, at every start | `~/.claude/river-board/` (or `$RIVER_BOARD_HOME`) | `board.py boards` drops an entry whose folder has no board |
| Page | `board.html` in a browser | the server's address | the person | the browser | closed |
| Agent and adapter | Claude Code or Codex. Each has one adapter, `agent_claude.py` or `agent_codex.py`, the only file that reads that agent's variables, folders, hook input and commands; the rest asks `agent.current()` (`agent.py:18`, `agent.py:31`) | the agent's name | the plugin | the plugin code | - |
| Conversation | One agent conversation | the agent's conversation id (`session_id()`, `agent_claude.py:32`, `agent_codex.py:33`), the same id its hooks get | the person | the agent | closed; on Claude Code `/clear` and a fork give a new id |
| Session | A name that owns cards; the pointer's name is the home session | the name | the person ("work on the board as X"), or the folder's name | `owner` on cards | its tab is closed: its open cards are archived |
| Home session | The session named in the pointer (`board_server.py:768`). It does the board-wide work: Compact, team note pushes to the phone, the phone page and its reads | the pointer's `session` | the conversation that opens the board | the pointer | the pointer changes |
| Phone page | A private claude.ai page with the open cards and their asks, where the person can reply; the home session publishes it and reads the replies on a schedule. Claude Code only | its slug, in `meta/mirror` | the home session, when the person ticks "Board on my phone" in the cog | claude.ai | the box is cleared |
| Waiter | `board.py wait --session <name>`, a background task of a Claude Code conversation (Codex has none) | the name: a second waiter for a name is refused while the first is connected (exit 3) | the conversation, at `/board` and again right after each wake, before it acts | a process | at every wake; with the conversation (exit 2); when its tab is closed (exit 4) |
| Hooks | Claude Code: `SessionStart` runs `meters-setup` and `board_hooks.py start`; `Stop` runs `board_hooks.py stop`. Codex: start, prompt and end of turn | - | the agent, from `hooks/hooks.json` (Claude Code) or `board.py init --agent codex`, when the conversation's process starts | the agent | the process ends; `/reload-plugins` reloads them on Claude Code |
| Hook sightings | `.claude/board/hooks_seen.json`: per conversation id, its agent and the last start, prompt and stop times, the last 50 conversations. No session name | the conversation id | the server, from each hook's `POST /api/seen` or `/api/turn` (`board_hooks.py:94`, `board_server.py:639`) | the board folder | pushed out by newer ones |
| Name map | `.claude/board/claude_ids.json`: session name to the last conversation id | the name | the server, when a waiter connects with `claude_session=<id>` (`board.py:857`, `board_server.py:680`) | the board folder | overwritten by the next waiter under the name |
| Doctor | `board.py doctor`, and the settings menu's Connection check (`GET /api/doctor`): agent, hooks installed, start and stop hooks seen, server, waiter, then one line per conversation the hooks were seen for. A waiter heard in the last 5 minutes counts as between replies | - | the person or a session | `board_doctor.py` | - |
| Team | A hub (`river_hub.py`) carries notes and shared cards between people's boards; a member is one board | the member id, in `.claude/board/team.json` | `board.py team join <link>` | the hub and each board | the member leaves |
| Card | A work stream, `owner` = a session name, numbered `W<n>`. A teammate's note arrives as an incoming card that belongs to no session until the person takes it; the morning digest card is run by the server | `W<n>` | a session, the person, the server or the hub | the board | archived |
| Sub-card | A card with `parent` and `sub`, numbered `W<n>.<k>`: a recurring card's result, a spin-off, or a card moved under another. Shown as chips on its parent and right after it in the list. A team note's card moved under a card takes that card's owner | `W<n>.<k>`; `formerNo` keeps its label before a move | `new-card --parent`; Move under and `move-under`; ← and → on the grip and `move-out` | the board | archived |
| Item | An ask, a decision, a note or a reply on a card | its id | a session or the person | the board | closed |
| Topic | One problem put to the person for a ruling: one decision item (`topics.md`) | the item | a session | the board | the item is closed |
| Plugin code | `board.py`, server, page, hooks, skill | its version | `claude plugin install`; Claude Code's auto-update | the plugin cache, one folder per version (or the clone, for a folder marketplace) | an old folder is removed 14 days after an update unless in use |

## 1.2 How the pieces work together

<!-- FIG:today -->

How a command finds its board and its code:

1. **Board:** the folder the command runs in, or its nearest parent with a pointer, the way git finds a repository
   (`find_project`, `board.py:2202`; `board_project`, `board.py:2218`). A `joined` pointer sends it on to another
   folder's board. With none it ends with exit 1, "No board here or in a parent folder" (`board.py:153`), and writes
   nothing. The hooks take their start folder as it is, with no upward search (`board_folder_of`,
   `board_hooks.py:68`).
2. **Code:** the skill names `<this skill's folder>/board.py`, the folder of the version the conversation loaded.
   The hooks run from the version the process registered.
3. **Server version:** a `board.py` newer than the running server replaces it. An older one works against a newer
   server and says nothing. A waiter whose server ended starts it again from its own folder, at its own version.
4. **New version:** Claude Code's auto-update puts it on disk. The header's update dot names the step: reload this
   page (the server is newer than the page), type `/reload-plugins` in your sessions (Claude Code installed a newer
   version than the server runs), or update (the marketplace publishes a newer one). Each running conversation stays
   on its old skill text and hooks until the person types `/reload-plugins`; a waiter moves to the new code at its
   next reply.

How a reply reaches a conversation (`REPLIES_THROUGH_HOOKS`, `agent_claude.py:23` and `agent_codex.py:22`):

- **Claude Code, through a waiter.** The person replies on the page; the server stores it at once; the session's
  waiter wakes and ends, which tells the conversation; the conversation stamps the reply read, starts its waiter
  again, then acts and writes back through `board.py` (`SKILL.md:159`). The waiter listens while the conversation
  works. "Listening" on the page means a waiter is connected; the page marks a session "not listening" after a minute
  without a waiter, ten while it has a running card or a reply not closed (`SKILL.md:178`), and `doctor` counts a
  waiter heard in the last 5 minutes as between replies (`board_doctor.py:26`, `:160`). The server keeps when each
  name's waiter was last heard, in memory only (`board_server.py:705`, `:725`).
- **Codex, through its hooks.** The start hook returns the board's status and any waiting replies
  (`board_hooks.py:166`); the prompt hook adds waiting replies to what the person typed; the end-of-turn hook
  continues the conversation with new replies (`board_hooks.py:195`). An idle Codex conversation reads nothing until
  one of its hooks runs.

<!-- FIG:messages -->

How the board knows which conversation is behind a session:

- Every hook run posts a sighting by conversation id: start, prompt or stop, with the agent (`board_hooks.py:94`).
  The server keeps them in `hooks_seen.json` (`board_server.py:639`). A sighting carries no session name.
- A waiter connects with `claude_session=<id>` (`board.py:857`); the server writes `claude_ids[name] = id` to
  `claude_ids.json` (`board_server.py:680`). This is the only place a name meets a conversation id, so a Codex
  conversation, which runs no waiter, is never named.
- `doctor` joins the two: one line per conversation the hooks were seen for, newest first, with its sightings, its
  name when a waiter gave one, and on Claude Code whether that name's waiter listens (`session_report`,
  `board_doctor.py:208`). It checks the board found from its own folder.
- Team boards share cards per person. A shared card carries no `owner` and no session name (`CARD_KEYS`,
  `river_hub.py:79`), so sessions stay on the Mac that holds the board. A team note taken under a card, or moved under
  one, takes that card's owner (`board_cards.py:104`).

What the home session does (P7): it is the session named in the pointer (`board_server.py:768`). Only its waiter wakes
for a Compact request, for each team note not yet pushed to the phone, for the cog's phone page switch, and when a
read of the phone page is due (`board.py:747`, `:769`, `:781`, `:720`; `SKILL.md:149-158`). Only it reads the phone
page and puts the replies sent from it on the board (`board.py:1568`). The phone page needs claude.ai's artifact tools,
so a Codex session has none (`codex/skill_preface.md:21`).

After a restart every waiter is gone, and the board cannot start a conversation: neither agent offers another process
a way to. Bringing a session back is done by hand: its last id from `claude_ids.json`; `claude --resume <id>` in the
board's folder, or the VS Code panel's past conversations opened in that folder; then the message
"/river-board:board, work on the board as <name>". A resumed Claude Code conversation listens only after that message.
Until the home session is back with its waiter, replies sent from the phone page are not read and team notes are not
pushed. After a plugin update the person types `/reload-plugins` in each conversation.

## 1.3 Two ways a command misses its board

Every lost connection on the board side comes down to one of two cases. Each was run on throwaway boards
(`review/consult-waves.md`, cases S and W); the lookup that decides them, `find_project` and `board_project`, is the
same on 0.35.3.

<!-- FIG:classes -->

| Case | What the command finds | What 0.35.3 does | Who is told |
|---|---|---|---|
| S: no pointer | Nothing in the folder or above it: the shell is in a sibling worktree, as on 12-17 | Exit 1, "No board here or in a parent folder", nothing written | The conversation, if it reads the error. The skill's rule "any other error: start it again" (`SKILL.md:166`) restarts it in the same folder |
| W: wrong pointer | A pointer nearer than the conversation's board: a board in a subfolder, a pointer copied into a worktree by git, a board in a workspace root | The waiter connects to that board, prints nothing and keeps running; the right board shows nobody listening; both boards now hold the conversation's id. `doctor` run there reports that board as fine | Nobody. Replies on the right board wait unread |

Case S fails loudly; case W loses replies without anyone being told.

## 1.4 What went wrong, 16 and 17 December

Seven times a session stopped hearing its cards, or never started. Each was found only when the person asked the
conversation why it did not answer.

| When (UTC) | What happened | Cause | Case | Objective |
|---|---|---|---|---|
| 12-16 13:32 | The start message for `river-board-mgmt` went into the wrong conversation (d159aa24), which then held two names | A name belongs to whichever conversation starts its waiter, and nothing shows which | name | O2 |
| 12-16 | The `testing` conversation (a8c6056c) wrote 47 talk lines and 0 turns reached the board | Its process started under 0.9.0; hooks are registered at process start | hook | O2, O5 |
| 12-16 | `/reload-plugins` in `river-board-mgmt` ended its waiter | The waiter is a background task; a second `/reload-plugins` on 12-17 did not end it | waiter lost | O2, O5 |
| 12-16 | A VS Code restart ended every waiter; `river-board-mgmt` stayed deaf until asked | A resumed conversation starts its waiter only at its next turn | waiter lost | O3 |
| 12-16 16:09 | A board server started in `indigo-worktrees/os-prep-references/indigo-plugin-base` | As 12-17, as far as the registry shows | S (code older than the refusal) | O1 |
| 12-17 09:50 | `llm-evalutors` (b2bb8234) wrote to its card from `indigo-platform`, then Claude Code put its shell back in `indigo-worktrees/evaluator-try/indigo-core/packages/evaluation/src/indigo/evaluation`; it started its waiter there with the 0.24.1 code, which made an empty board on a new server (port 49588). It listened there for 51 minutes; its T2 and T7 replies went unread until the person asked at 10:41 | The board is found from the shell's folder. Today's code refuses there (case S); `indigo-worktrees` is not under `indigo-platform`, so it still does not reach the board | S (code older than the refusal) | O1 |
| 12-16 (Roy) | Roy's session waited on a board in a subfolder; its replies were lost | Not known: either older code made a board there (S) or the subfolder held a pointer (W) | S or W | O1 |

What the cases share: a conversation finds its board by the folder its shell happens to be in, finds its code by the
folder its skill was loaded from, and listens through a background task its own process can lose. All three drift,
and nothing tells the conversation.

## 1.5 On 0.35.3: what still happens

Each case below was run on throwaway boards with the 0.35.3 `board.py` (663b4c1), or read from this machine's
transcripts.

| Case | On 0.35.3, by a run | Since 12-17, from the transcripts | What wave 1 changes |
|---|---|---|---|
| S: no pointer | Exit 1 at once, stderr "No board here or in a parent folder. Open one with /board, or join one.", nothing written | Three refusals, each rerun from `indigo-platform`: 12-17 20:17:57 `llm-evalutors` (b2bb8234), its waiter, shell in `indigo-worktrees/evaluator-try`, restarted 20:17:59; 12-20 08:27:38 `workflow-model` (e30c3bf3), a batch, shell in `indigo-system-tests`, a sibling repo where Claude Code had also moved its primary folder, rerun 08:27:41; 12-20 09:03:19 the home session (fc10a585), a batch after a `cd` into its scratchpad, rerun 09:03:21. No conversation started inside `indigo-worktrees` (its three Claude Code project folders hold 0 transcripts): the shell lands there because sessions `cd` into effort worktrees, and Claude Code keeps a `cd` that lands inside a working directory | D11 B turns the refusal and the retry into a connect with one printed line |
| Two names, one conversation id | Waiters `alpha` and `beta` with one id both connect to one board and both are listed as listening; `beta`'s waiter prints nothing and keeps running. `claude_ids.json` holds both names with the same id: the server records the second name without refusing (`board_server.py:680`) | - | D20 A's test reproduces it; it passes silently today |
| W: nearer pointer | The waiter started below an inner board connects to it and starts that board's server; after 3 s it has printed nothing on stdout or stderr and still runs. The outer board shows nobody listening, and both boards' `claude_ids.json` hold `alpha` with the same id | Cannot happen on this machine today: one pointer (`indigo-platform/.claude/board.json`), one registered board, and no ops repo tracks a `board.json` in git | D15 B ends it with exit 5 in place of the silent connect |
| Missing hook | Hooks are loaded at process start; `doctor` detects a missing one (`board_doctor.py:22`, `:72`), and nothing prevents it | - | Nothing in wave 1 (D9, wave 2) |
| Waiter lost to `/reload-plugins` or a VS Code restart | Still possible. The page and `doctor` show "not listening"; the conversation starts its waiter again only at its next turn | - | Nothing in wave 1 (D22, D10, wave 2) |

The run used its own `RIVER_BOARD_HOME` and a made-up conversation id. Afterwards no server was alive, the folder
was removed, and the live registry still held its one entry.

# Part 2. The target design

## 2.1 Objectives (confirmed 12-21)

Proposed on 12-20 and confirmed by the person on 12-21.

| # | Objective | Gap it closes (2.2) | Decisions |
|---|---|---|---|
| O1 | Find the right board, or say so: every command and waiter, from any folder of the project or a worktree, reaches the board its session belongs to, or stops with a plain message | Case W is silent; `doctor` checks the board of its own folder | D15, D11, D19, D20, D21 |
| O2 | One visible record per session: name, agent, conversation id, folder, last seen, listening (waiter or hooks), for both agents, on the page and in `doctor` | Names come only from waiters; Codex sessions are never named; the page shows no conversation | D1, D9, D22 |
| O3 | Bring sessions back after a restart, the home session first (it reads the phone page and pushes team notes): a sessions list with each session's folder and resume command; a resumed conversation reconnects with one message, later by itself if a hook can do it. The board never starts a conversation | No list; resume by hand from `claude_ids.json`; a resumed Claude Code conversation is deaf until a message; phone replies wait for the home session | D10, D24 |
| O4 | Cards follow sessions: move a card to another session; sub-cards owned by another session than their parent | No command; `owner` is written by hand | D3, D5 |
| O5 | An update reaches running conversations with the fewest steps: at most `/reload-plugins`; waiter and server on the installed version | A reload per conversation; the server runs the newest `board.py` that ran, or a waiter's own | D14, D23 |
| O6 | Test river-board changes beside the live board without touching it | By hand, with `RIVER_BOARD_HOME` and a scratch folder | D16, D18 |

Not objectives: the board starting or resuming a conversation (neither agent offers another process a way to);
sessions shared across machines through the hub (the hub shares people's cards, P5).

## 2.2 Gaps on 0.35.3

| Objective | What 0.35.3 does | What is missing |
|---|---|---|
| O1 Right board | A command finds the nearest pointer up from its folder (`board.py:2202`); with none it refuses (case S). `doctor` checks the board found from its own folder | Case W (a nearer pointer of another board) is silent, and `doctor` run there reports that board as fine. Case S refuses where the conversation's board is known from its id. The Stop hook does not post from a folder below or beside the board (`board_hooks.py:68`) |
| O2 Record | The name-to-id map comes only from waiters (`board.py:857`, `board_server.py:680`). Hook sightings carry the id and agent but no name (`board_hooks.py:94`). `doctor` lists conversations with their sightings and, when a waiter gave one, their name (`board_doctor.py:208`); it reports a conversation whose start hook was not seen, with the fix (`board_doctor.py:123`) | One record keyed by conversation id: name, agent, folder, start, prompt, stop, waiter. The server's last-heard time per name (`board_server.py:705`) is in memory only. The page and `doctor` use two "not listening" rules (1 or 10 minutes, `SKILL.md:178`; 5 minutes, `board_doctor.py:26`). A Codex session gets its name from the hooks, which know the folder's session name (`server_of`, `board_hooks.py:80`). The page shows none of it. A session can take a name and start its waiter with no card, and then reports only in its console: the `performance` session on 12-21 at 08:54 |
| O3 Relaunch | `doctor` lists conversations newest first with their sightings. Phone page reads and team note pushes wait on the home session's waiter (`board.py:720`, `:769`). The Codex start hook returns the board's status and waiting replies (`board_hooks.py:166`); the Claude Code one only records the sighting (`board_hooks.py:178`) | A sessions list with each session's folder and resume command, the command given by the adapter (P1). Claude Code: `claude --resume <id>`; Codex: not checked (`docs/agents/codex.md:82` names `codex exec resume <id>` for headless runs only). The Claude Code board line in the same `start()`; whether it makes a resumed conversation act before a message is not tested |
| O4 Cards | Move under changes a card's number and parent; it keeps the owner, except a team note's card, which takes the parent's owner (`board_cards.py:104`) | A move to another session for any card. `owner` stays local (P5), so a move never reaches the hub |
| O5 Versions | The server restarts on the newest `board.py` that runs; a waiter switches to new code at its next reply; skill text and hooks only after `/reload-plugins`. The update dot shows a server older than the installed version | A waiter that restarts the server on the installed version (`installed_version`, `board_server.py:403`), not its own |
| O6 Test boards | `RIVER_BOARD_HOME` and a scratch folder isolate a test board | Named instances (D18) |

## 2.3 Principles the design follows

| # | Principle | Evidence | What it means here |
|---|---|---|---|
| P1 | Everything agent-specific sits in one adapter per agent; the rest asks `agent.current()`. A test fails when another file names an agent's variables, folders or commands | `agent.py:18`, `tests/test_agent_guard.py`, reference.md "Agents" | The conversation id, the resume command and every hook input are read through the adapter; the record and the sessions list name no agent's commands themselves |
| P2 | A reply reaches a conversation by a waiter (Claude Code) or by the hooks at start, prompt and end of turn (Codex). "Listening" means a waiter only on Claude Code. A woken conversation starts its waiter again before it acts, so the waiter listens during the turn | `agent_claude.py:23`, `agent_codex.py:22`, `board_hooks.py` `start`, `prompt`, `stop`; `SKILL.md:159` | The record's "listening" is "waiter" for Claude Code and "hooks" for Codex; checks about a waiter (D15, D19, D22) apply to Claude Code only |
| P3 | The hooks are the board's sensor of conversations: each sighting is kept per conversation id in `hooks_seen.json`; `doctor` and the Connection check read it | `board_hooks.py:94`, `board_server.py:639`, `board_doctor.py:208` | The record grows out of the sightings: the hooks add the session name, the waiter adds its name and connect times |
| P4 | The server is a plain local store; the session owns its card's content, times included. It keeps two liveness maps in memory: page presence and when each name's waiter was last heard | `board_server.py` (no time check but a parked card's `due`, line 579); `board_server.py:457`, `:732` | The record is written by the server from what waiters and hooks send; it judges nothing but the two marks of D1 |
| P5 | The team hub shares cards per person. A shared card carries no `owner` and no session name | `river_hub.py:79`, `board_share.py` | Records, sessions lists and card moves stay local; nothing here touches the hub |
| P6 | Each pull request carries its changelog entry and version; the update dot announces it | `CHANGELOG.md` header | Each wave is one pull request with its CHANGELOG lines and version bump |
| P7 | The home session does the board-wide work: Compact, team note pushes, the phone page and its reads. Only its waiter wakes for them, and only it reads the phone page | `board_server.py:768`; `board.py:720`, `:747`, `:769`, `:781`, `:1568`; `SKILL.md:149-158` | The sessions list puts the home session first (D24); a home name held by the wrong conversation, or its waiter on a wrong board, also stops phone reads and team pushes (D7, D15) |

## 2.4 The concepts and how they relate

```
person
 └── board            one per project folder the person picks (pointer + .claude/board/)
      ├── server      one per board, started on demand, replaced by newer code
      ├── record      one per conversation id: name, agent, folder, sightings, waiter   (wave 1)
      │                fed by the hooks (both agents) and the waiter (Claude Code)
      ├── session     a name; the record says which conversation holds it
      │                the home session (the pointer's name) also reads the phone page and pushes team notes
      │    └── card   owner = the session name (an incoming team note: none until taken)
      │         ├── item       asks, decisions, notes; a topic put to the person = one decision item
      │         └── sub-card   W<n>.<k>: a result, a spin-off or a moved card, shown under its card
      └── page        shows the record on chips, tabs and the sessions list

conversation (Claude Code or Codex id) ── holds ──> one session name on one board
             Claude Code: listens through a waiter      Codex: through its hooks, no waiter
                              ── finds ──> its board by the folder; the record refuses a wrong one (wave 1)
                                           and answers when no folder has one (wave 1 or 2)
registry (~/.claude/river-board/boards/) ── lists the boards; read to find the records
team hub  ── carries notes and shared cards between people's boards; this design does not change it

later, each with its incident: instances for test boards, a code record and launcher, a machine sessions registry
```

| Concept | Identity | Made by | Ends when | Changes from today |
|---|---|---|---|---|
| Session record | the conversation id, on its board | the server: at each hook sighting (with the folder's session name) and when a waiter connects or leaves (with its name) | the tab is closed (`closedAt`, wave 2) | new (wave 1); grows out of `hooks_seen.json`; `claude_ids.json` stays beside it |
| Sessions list | - | the page and `board.py sessions`, from the records | - | new (wave 1 with D24 B) |
| Board lookup | - | `board.py` `board_project`, before any command connects or writes | - | the record can stop a command (wave 1) and answer when no pointer is found |
| Card, item, sub-card | as today | as today | as today | a card moved to another session wakes its new owner (D3) |

Relations that hold everywhere:

- The folder decides which board a command reaches. The record never sends a command to another board while a
  folder has one; it can only stop a command and say which board is this conversation's.
- A session name is held by one conversation at a time; a new holder is shown on the page.
- A Codex session has no waiter: its record comes from its hooks, and it counts as listening while its hooks are
  seen.
- A topic is an item; a sub-card is a card. Neither replaces the other.

## 2.5 Lifecycle, end to end

| Stage | Today | Target | Wave |
|---|---|---|---|
| 1. Open a board | The conversation writes the pointer by hand | `board.py open` writes it and refuses a folder that has one | later |
| 2. Server | One per board, started by any command, replaced by a newer one | A waiter restarts the installed version's server, not its own | 2 |
| 3. A conversation joins | Claude Code: the waiter connects and `claude_ids.json` is written. Both agents: the start hook records a sighting by id | The server also writes the record: id, agent, name, folder; shown on the page and in `doctor` | 1 |
| 4. A command finds the board | The nearest pointer up from the shell's folder | The same; refused when the conversation is recorded on another board and never on this one; with no pointer, the one board it is recorded on | 1 |
| 5. Listening | Claude Code: a background waiter, started again after each wake before the conversation acts. Codex: the hooks hand over replies | Claude Code: the waiter's first line names the board, the name and since when it listens there | 1 |
| 6. Turns | The Stop hook posts from its start folder only | The Stop hook finds the board through the record; on Claude Code it checks a waiter runs | 2 |
| 7. A new version | Auto-update; the update dot; `/reload-plugins` per conversation | As today; a launcher only with its incident | later |
| 8. Restart or resume | Waiters die with the process; a Claude Code conversation is deaf until a message, and its start hook only records the sighting; phone replies wait for the home session. A Codex start hook returns status and waiting replies | A sessions list with each session's folder and resume command, the home session first (D24 B); a board line from the Claude Code start hook, after a test (D10) | 1, 2 |
| 9. Cards between sessions | A plain `owner` write. Move under keeps a card's owner, except a team note's card, which takes the parent's (`board_cards.py:104`) | "Move to session" on any card; closing a tab offers to move its cards | 1 with D24 B, 2 |
| 10. Leave or end | Closing a tab archives the cards; the end mark lives 600 s in memory | `closedAt` on the record; `/clear` marks the session ended | 2, later |

## 2.6 Folder pointer or conversation id

Both stay. Three forms were weighed for how a command uses them.

| Form | What decides the board | Case S (no pointer) | Case W (wrong pointer) | Risk |
|---|---|---|---|---|
| a. Folder only (today) | the nearest pointer | refused | silent | as today |
| b. Folder decides, record checks (recommended) | the nearest pointer; the record can stop a command, and answers when no pointer is found | reaches the one recorded board, one printed line | the command ends at once and names both boards | one refusal the first time a conversation uses a second board |
| c. Id first (binding) | the conversation's binding, then the folder | reaches the bound board | reaches the bound board | every command can go to a board other than the folder's, without a word |

Scenarios where they differ (from `review/consult-waves.md` A.3):

| Scenario | a. Folder only | b. Folder decides, record checks | c. Id first |
|---|---|---|---|
| 12-17: shell in a sibling worktree, no pointer | "No board here" | reaches the board | reaches the board |
| A pointer copied into a worktree by git, or a board in a workspace root | wrong board, silent | the command ends and names both boards | right board |
| A test of a river-board change on a scratch board, `RIVER_BOARD_HOME` forgotten | scratch board: right | refused until the test passes `--project` or uses a made-up conversation id | the live board: wrong, and silent |
| A deliberate move to another project's board | `cd` there, `/board` | refused once, with the command to use | the binding must be moved first |
| A conversation's very first waiter lands on a wrong board | silent | silent: no record yet | silent: the first join uses the folder |
| `/clear`, a fork | folder rule | folder rule (new id, no record) | folder rule (new id, not bound) |

Reading: b fixes the same incidents as c, without sending a command anywhere the folder did not point. A refusal
cannot write to a wrong board; it hands the choice to the conversation with both commands. Ending the waiter is also
the only signal that reaches a conversation from a background task without it asking: a running waiter's output is
not delivered until the task ends or is read. Binding first stays in "later", and needs a redesign before it is built:
a scratch board has to refuse or ask, not redirect.

## 2.7 New versions: today and the next step

**Delivery** is solved: one install command, and Claude Code's auto-update puts a new version on disk. The update dot
tells the person which step is due. **Activation** stays with the person: each running conversation keeps its old
skill text and hooks until `/reload-plugins` or a restart.

| Question | Today | Target |
|---|---|---|
| How a new version gets on disk | Claude Code auto-update | The same |
| How a running conversation starts using it | `/reload-plugins` in each conversation; a waiter moves to the new code at its next reply | The same; a launcher later, with its incident |
| Which version runs the server | The newest `board.py` that ran a command, or the waiter's own after a crash; the update dot shows when the installed version is newer | The installed version, also when a waiter restarts it (wave 2, D23) |
| A development clone | A folder marketplace is re-read from the clone by `/reload-plugins`; `claude plugin update` says "nothing to update" (seen 12-17 and 12-18) | Later: a pin (D14) |

## 2.8 Robustness to changes in the agents

| Agent feature | Documented | Used today | Used by the target | If it changes | Fallback |
|---|---|---|---|---|---|
| `CLAUDE_CODE_SESSION_ID` in shell commands | Yes; new on `/clear` and a fork | Talk lines, waiter, meters, read through the adapter | Record, the check and the lookup (wave 1), through the adapter | No record is written by the waiter | The folder rule, as today |
| The adapters (`agent_claude.py`, `agent_codex.py`) | ours | Every read of an agent | The same; each new read, the resume command included, goes there | One file per agent to change | - |
| `session_id`, `source`, `background_tasks` in Claude Code hook input | Yes | `session_id` in every hook | The record's sightings; Stop hook lookup and waiter check (wave 2); start hook board line | Those hooks do nothing | Today's behaviour |
| Codex hooks (start, prompt, end of turn) | Yes (`docs/agents/codex.md`) | Replies and sightings for Codex | The record's Codex rows and their name | No Codex record | The folder's session, as today |
| `installed_plugins.json` | Yes | The update dot | The server a waiter restarts (wave 2) | The dot goes quiet | The waiter's own version, as today |
| `/reload-plugins` | Its effect on background tasks is not stated | The remedy the update dot names | - | - | A restart |
| The shell's folder after a `cd` | Reset outside the working folders | The board lookup | The board lookup, checked by the record | - | The record |
| Skill text after compaction | The first 5,000 tokens are kept (about 20 KB of the 95.6 KB skill) | "Wake-up" (`SKILL.md:133`, ending at byte 17,869) survives; later sections do not | New waiter rules go into "Wake-up" | - | - |
| Background tasks | End with the process; not restored on a resume | The waiter | The waiter; the Stop hook checks it runs | - | The start hook's board line |

Wave 1 depends only on the conversation id and on files that exist today.

# Part 3. Waves

Each wave is one pull request from us, built on Roy's latest main, with its tests, CHANGELOG lines and version (P6).
Roy asked for this split: wave 1 now, later waves only when an incident shows the need; the incident is written into
the later wave's pull request. Wave 1 adds two steps of ours to his (D15 B, D11 B) and one skill fix (D19).

Wave 1 shipped as 0.38.0 (PR 10, merged 12-21, on Roy's 0.37.0). Wave 2 ships as 0.39.0, a pull request to
roy651/cc-plugins from the fork, built on Roy's latest main.

## Wave 1: who holds a name, and which board a waiter waits on

| # | Step | Proposed by (nothing built yet) | Decision | Size (code / tests, lines, estimated for a waiter-only record; re-estimated in Stage 2 (analyze)) |
|---|---|---|---|---|
| 1 | One record per conversation id, fed by the hooks (with the folder's session name) and the waiter, beside `claude_ids.json` | Roy (his wave split) | D1 | 45 / 50 |
| 2 | The record on the page and in `doctor`: info click, one-line hover, a mark for two abnormal states | Roy (his wave split) | D1 | 55 / 40 |
| 3 | The waiter's first line names the board, flushed | Roy (his wave split) | D15 | 12 / 25 |
| 4 | Tests: 12-16 13:32 reproduced, mixed versions both ways | Roy (his wave split) | D20 | 0 / 60 |
| 5 | The check, in every command (`board_project`, beside step 6): a command ends when its conversation is recorded on another board and never on this one | us | D15 B, scope A | 40 / 70 |
| 6 | No pointer: use the one board the conversation is recorded on | us (Roy had it as wave 2 step 4) | D11 B | 10 / 30 |
| 7 | Skill: a refusal is not retried | us | D19 | 8 skill lines |
| 8 | Sessions list (`board.py sessions` and a Sessions panel, the home session first) and "Move to session" on any card | us | D24 B, D3 | 40 / 40 |

Roy's steps alone are about 110 lines of code and 175 of tests; steps 1 to 7 about 160 and 275; with step 8 about
200 and 315. These sizes are estimated for a waiter-only record; re-estimated in Stage 2 (analyze). Steps 5, 6 and 8 read files that exist today (each board's records and `claude_ids.json`, and the boards
registry) and add one command, `board.py sessions`. If Roy keeps wave 1 to his steps, 5 and 6 go together as the
first step of wave 2, and the wave 1 test does not present the wrong-pointer case as fixed; D11 B (step 6) is the
first step to drop. Step 8 is in wave 1 by D24 B.

What wave 1 does not do: send a command to any board other than the folder's, add a hook (step 1 adds the session
name to the sighting the existing hooks already send), or touch install and versions. Its code reads the
conversation id through the adapter (`agent.current().session_id()`) and leaves incoming team cards out, as `owns()`
does.

## Wave 2: right after wave 1, except 2e and 2f

Ruled 12-21 (timing B): 2a, 2b, 2c, 2d and 2g follow wave 1 directly, about 140 lines of code and 190 of tests; 2e
and 2f wait for their incident. The evidence for each step is in the last column. In this order; each after its
scratch test where one is named.

| Step | What it does | Decision | When | Evidence |
|---|---|---|---|---|
| 2a. Stop hook finds its board through the record | Posts when its `session_id` holds a name on the board; one change in `board_folder_of` | D21 | right after wave 1 | 1.5 case S: shells in sibling worktrees and repos |
| 2b. Stop hook checks a waiter runs | At turn end on Claude Code, no `board.py wait` among the background tasks: tell the conversation to start one | D22 | right after wave 1 | 1.4: two waiters lost on 12-16; 1.5: still possible |
| 2c. Board line at start | `board_hooks.py` `start()` gives a Claude Code conversation its board line after a resume or a compaction, beside the Codex path | D10 | right after wave 1 | 1.4: the VS Code restart of 12-16 |
| 2d. The installed version's server | A waiter restarts the installed version's server, not its own | D23 | right after wave 1 | case R on throwaway boards (D23); no incident in 1.4 or 1.5 |
| 2e. `closedAt` on the record | The record keeps the close | D10 | on its incident: a closed tab coming back after 600 s or a server restart | - |
| 2f. Move cards when closing a tab | The close dialog offers "Move its open cards to <session>" | D3 | on its incident: cards brought back by hand after a close | - |
| 2g. Missing-hook mark | Shows `doctor`'s "not seen for this session" per session on the page | D9 | right after wave 1 | 1.4: the `testing` conversation; 1.5: missing hook |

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
| Fork from the card | A card to hand to another conversation | D4 |

# Part 4. Decisions

| Id | Decision | Objective | Recommended | Wave | Roy | Status |
|---|---|---|---|---|---|---|
| D1 | The session record | O2 | A: one record per conversation id, beside `claude_ids.json`, info click; one "not listening" rule: B, the page's | 1 | wave 1 | ruled A 12-21; sub-question B |
| D15 | A command on a board that is not its conversation's | O1 | B: the check, in every command | 1 | first line only | ruled B 12-21; scope A |
| D11 | No board found from the folder | O1 | B: the one recorded board | 1 | wave 2 | ruled B 12-21 |
| D19 | The skill and a waiter's refusal | O1 | A: not retried | 1 | - | ruled A 12-21 |
| D20 | The incident the wave 1 test reproduces | O1 | A: 12-16 13:32 | 1 | "one of the six" | ruled A 12-21 |
| D24 | Relaunching conversations after a restart | O3 | B: sessions list, home session first, and Move to session | 1 | - | ruled B 12-21 |
| D21 | The Stop hook outside the board's folder | O1 | A: through the record | 2 | - | ruled A 12-21 |
| D22 | A conversation that believes it listens | O2 | A: the Stop hook checks | 2 | - | ruled A 12-21, after a test |
| D10 | Reconnecting after a restart | O3 | A: board line in the start hook | 2 | wave 2 | ruled A, after a test |
| D23 | Which version a restarted server runs | O5 | A: the installed one | 2 | - | ruled A 12-21 |
| D3 | Moving a card to another session | O4 | A: "Move to session" on the card, then from the tab close | card action 1, tab close 2 (on its incident) | wave 2 | in wave 1 by D24 B |
| D9 | A conversation without the plugin's hook | O2 | show `doctor`'s finding on the page | 2 | - | ruled: detect it |
| D2 | One conversation, several names | O2 | B: refuse | later | - | ruled B, re-confirmed 12-21 |
| D7 | `/board` with no name | O2 | A: ask at once | later | - | proposed |
| D4 | Forking a card's work | O4 | A: the command on the card | later | not now | proposed |
| D5 | Sub-cards | O4 | A: across sessions only; the rest is built | later | not now | proposed, reduced |
| D6 | Folder and memory | - | A: the board does not copy memory | - | - | proposed |
| D8 | A busy session and new replies | - | C | later | not now | ruled C |
| D12 | Machine registry | O3 | not needed for waves 1 and 2 | later | not now | proposed |
| D13 | One server per board | - | A: as today | - | - | proposed |
| D14 | New versions in running conversations | O5 | A: launcher on top of auto-update and the update dot | later | not now | proposed |
| D16 | Several boards: live and test | O6 | A: instances | later | not now | proposed |
| D17 | Where a board lives | O1 | A: only in a project folder | later | - | proposed |
| D18 | Instances | O6 | A, naming form a | later | not now | ruled form a |

Rulings from the person on 12-17 for the later waves: Q1 B (`/clear` marks the session ended), Q2 B (refuse a
second name), Q3 A (accept a name whose holder is not listening, and show it), Q4 C (a new version applies
automatically, shown on the page with a pin), Q5 C (test in a VS Code tab with an instance; a `--plugin-dir` terminal
for changes to hooks, the command file or `plugin.json`).

## Wave 1 decisions

### D1. The session record

**Question.** How does anyone see which conversation is behind a session name, for both agents?

**Situation.** 12-16 13:32: the start message for `river-board-mgmt` went into conversation d159aa24, which already
held `genai-ingest`. For a quarter of an hour two names led to one conversation, and the conversation opened for W8
and W9 held none. The page showed nothing; it was found when the person asked. Today the same would show only in
`doctor`'s per-conversation lines, and only for Claude Code: a Codex conversation runs no waiter, so
`claude_ids.json` never names it (`board_server.py:680`).

<!-- FIG:names -->

**Where it runs.** The server writes the record from what the hooks and the waiter send; the page and `doctor` show
it.

**What changes.** One record per conversation id, in a file beside the board's data, written whole by the server
under its lock like `claude_ids.json`. It grows out of `hooks_seen.json` (`board_doctor.py:72`): agent, last start,
prompt and stop. Added:

- The session name. The hooks send the folder's session name with each sighting; `server_of` already has it
  (`board_hooks.py:80`, from the pointer through `board_folder`, `board.py:367`). A Codex conversation works under
  that name. A Claude Code conversation can work as another name ("work on the board as X"), which only its waiter
  carries; when a waiter connects, its name is the record's name and wins over the folder's name.
- Open question: a Codex conversation has no waiter, so a second Codex session in the same folder ("work on the
  board as <name>") would be recorded under the folder's session name. How such a session gets its own name is not
  decided.
- The folder the hook or waiter ran in; the waiter's last connect and its last-heard time, kept on disk (the server
  keeps the last-heard time per name in memory only today, `board_server.py:705`); for the name, the previous
  conversation id and when it changed.
- The conversation id is checked against `^[A-Za-z0-9-]{1,100}$`, because it is shown in a command to copy.

It reaches the page in the `listening` event, which already goes to every page when a waiter connects or leaves, and
`doctor`'s `session_report` (`board_doctor.py:208`) reads names from it instead of from `claude_ids.json` alone, so
Codex conversations are named there too. Snapshots and the read-only copy read collections, so the record stays out
of both.

On the page: the header's listening chip, which every board has, carries the home session's record; on a board with
two or more sessions, each owner chip and tab carries its own. A one-line hover ("d159aa24 · Claude Code · listening
since 13:32 · started in indigo-platform"; for Codex "hooks seen 14:02") and an info click that opens the detail with
the resume command to copy. Two states show without hovering, as a mark like "not listening": one conversation holds
two names, and the conversation behind a name changed while the previous one was seen minutes before. The page and
`doctor` read "not listening" from the record's last-heard time with one rule (the sub-question below).

<!-- FIG:mock -->

**Options.**

- **A. Record beside `claude_ids.json`.** About 100 lines of code and 90 of tests (estimated for a waiter-only record; re-estimated in Stage 2 (analyze)). An older server that comes back
  (a waiter restarts the server from its own version, case R) still reads and writes `claude_ids.json`, and the
  meters keep reading it.
- B. Record in place of `claude_ids.json`. About 8 lines fewer. Each time an old server comes back it starts with no
  ids and the record goes stale without anyone seeing it.
- C. The conversation id replaces the name as a card's owner, and the name becomes a label. Every `owner` changes,
  and the hub's rule that sessions stay local (P5) would need a second look. Not recommended.

**Recommendation.** A, with the info click as the way in and the hover as a summary. Remove `claude_ids.json` in a
later release, after D23.

**Sub-question: one "not listening" rule.** Today the page marks a session "not listening" after a minute without a
waiter, ten while it has a running card or a reply not closed (`SKILL.md:178`); `doctor` reports a waiter heard in the
last 5 minutes as "between replies", information, and later as a problem (`board_doctor.py:26`, `:160`). With the
waiter started again before the conversation acts (`SKILL.md:159`), a normal gap is the few seconds between a wake
and the restart; a longer gap means the conversation is in a long tool call or lost its waiter.

- A. `doctor`'s rule for both: 5 minutes. The page waits longer before marking an idle session; a busy session with a
  running card is marked after 5 minutes in place of 10.
- **B. The page's rule for both: 1 minute, 10 with a running card or a reply not closed.** `doctor` reads the
  record's last-heard time and says what the person sees on the page; a lost waiter of an idle session shows within a
  minute.

**Recommendation.** B: the page is what the person reads, its rule already tells a busy session from an idle one,
and `doctor` then agrees with it.

**Roy.** Wave 1: "the conversation behind the session name, on chip and tab, maybe on hover or an info click".

**Ruling.** Ruled 12-21: A, with the info click and hover; sub-question B, the page's 1 / 10 minute rule.

### D15. A command on a board that is not its conversation's

**Question.** When the folder finds a board, and it is not the conversation's, what happens?

**Situation.** Case W, run on throwaway boards: board Outer in `proj`, board Inner in `proj/sub`. Conversation
`alpha` listened on Outer, its waiter ended, and it was started again from `proj/sub/deeper`. The waiter connected
to Inner, printed nothing and kept running; Outer showed nobody listening. On 0.35.3 the lookup is the same
(`board.py:2202`), and `doctor` run from `proj/sub/deeper` reports Inner as fine. In real use: a `.claude/board.json`
tracked by git, so every `git worktree add` copies it and a waiter there makes an empty board; a board in a workspace
root, which every folder below it without a nearer pointer reaches; or Roy's case, if his subfolder held a pointer. When the waiter is the home session's, phone page reads and team
note pushes stop on its own board as well (P7).

**Where it runs.** In every command (scope ruled A, 12-21): `board_project` in `board.py` (`board.py:2218`), beside
D11, only when no `--project` is given and the command has a conversation id (`agent.current().session_id()`). A
write such as `board.py batch` from the W case otherwise lands on the other board without a word, which O1 rules out.

**What changes.** One function reads the boards registry and, for each board whose folder still has a pointer, its
records and `claude_ids.json`, and returns the boards where this conversation's id is recorded. No server is started
and no request made. `board_project` calls it before anything connects or writes, because a waiter's connect records
the id on the wrong board and a write lands there. A test of a river-board change on a scratch board, run from a real
conversation, is refused until it passes `--project` or uses a made-up conversation id.

**Options.**

- A. The first line only (Roy's wave 1). The waiter prints "Listening on Inner (proj/sub) as alpha". A running
  waiter's output reaches the conversation only when the task ends or the conversation reads it, so the skill
  would add a read after every start: one more tool call per wake, kept only as long as the rule is remembered.
  About 12 lines.
- **B. The check.** The command ends at once with a new exit code 5 when this conversation is recorded on at least
  one board and not on the one the folder found: "This conversation is alpha on Outer (proj) and has never listened
  on Inner (proj/sub), the board found from this folder. To listen on its own board: `board.py wait --project proj
  --session alpha`. To join this one: `board.py wait --project proj/sub --session alpha`." With `--project` it starts,
  and is not refused there again; any other command says the same with its own `--project` form. About 40 lines and 70
  of tests, the scope in every command included.
- C. Binding first: the id decides for every command. About 150 lines and 150 of tests. A test on a scratch board
  with `RIVER_BOARD_HOME` forgotten goes to the live board without a word.

**Limits of B.** A conversation's very first command on a board, before any waiter connected, is in no record, so a
first wrong board is not caught; the first
line and the "not listening" mark remain there. After one connect to a wrong board (through `--project`, or before
this change) the conversation is recorded on both and is not checked between them.

**Recommendation.** B in wave 1, with A's first line kept as information ("listening here since 12-16 13:32", or
"first time on this board"), not "n open cards of yours": a just-joined session has no card yet, and a waiter under
the home name counts every unowned card as its own.

**Roy.** Wave 1 = the first line. On replacing folder pointers by session binding: not now. B is not binding: the
folder still decides, and the record can only stop a command (2.6, form b).

**Ruling.** Ruled 12-21: B, with A's first line kept; the check runs in every command (scope A).

### D11. No board found from the folder

**Question.** When no pointer is found in the folder or above it, what happens?

**Situation.** 12-17 09:50: `llm-evalutors` started its waiter from
`indigo-worktrees/evaluator-try/indigo-core/packages/evaluation/src/indigo/evaluation`, a sibling of
`indigo-platform`. The 0.24.1 code it ran made an empty board there. Today's code ends with exit 1 "No board here"
(`board_project`, `board.py:2218`; case S), and the skill's rule then starts it again in the same folder. On 0.35.3
case S cost one retry each time it happened after 12-17 (see 1.5).

**Where it runs.** `board.py`, where it looks for the pointer (`board_project`), for every command.

**What changes.** With no pointer, the function of D15 is asked for the boards this conversation is recorded on.
Exactly one: use it and print "No board here or above: using indigo-platform (`/Users/.../indigo-platform`), where
this conversation is llm-evalutors". Several: exit with the list and ask for `--project`.

**Options.**

- A. As today: refuse. The conversation must `cd` or pass `--project`.
- **B. The one recorded board.** About 10 lines on D15's function, 30 of tests. "Exactly one" rather than "the newest":
  it needs no time field and never guesses between two boards.
- C. Binding first (as D15 C).

**Recommendation.** B, in wave 1 when D15 B is in, as it shares its function; otherwise in wave 2 with D15 B as
one step. If only one of the two goes in, take D15 B: case S already fails loudly. On 0.35.3 case S costs one retry
(1.5), so D11 is a convenience, and it is the first step to drop if Roy wants wave 1 smaller.

**Roy.** Wave 2, step 4: "a session in a sibling worktree finds its board through the record, when no pointer".

**Ruling.** Ruled 12-21: B.

### D19. The skill and a waiter's refusal

**Question.** What does the conversation do when its waiter refuses?

**Situation.** "Wake-up" in `SKILL.md` says: "If it ends with any other error, say so once in the chat and start it
again" (`SKILL.md:166`). The 12-17 waiter, on today's code, ends with exit 1 "No board here"; the rule starts it
again in the same folder, which fails the same way.

**Where it runs.** The skill text, in "Wake-up". Claude Code only; the Codex skill starts no waiter.

**What changes.** "No board here" (exit 1) and exit 5 (D15) are not retried: run the command the waiter printed, or
`cd` to the board's folder, and say so in the chat. In "Wake-up", because after a compaction only the first part of
the 95.6 KB skill is kept, and "Wake-up" is in it.

**Options.** **A. Add the rule** (about 8 lines). B. Leave it: a refusal is retried until someone notices.

**Recommendation.** A, in wave 1, with or without D15 B: the waiter refuses, and nothing tells the conversation what
to do with the refusal.

**Ruling.** Ruled 12-21: A.

### D20. The incident the wave 1 test reproduces

**Question.** Roy asks for "a test that reproduces one of your six incidents and passes with the change". Which one?

**Situation.** Roy's subfolder case asserted on the printed first line would pass while the reply still goes
unread; Roy's case is not one of the six, and its mechanism is not known.

**Options.**

- **A. 12-16 13:32 (two names, one conversation).** Two waiters connect with one id under two names: the record
  names both and the page marks both (a page test under node). Fails on 0.35.3, passes after. With D15 B and D11 B
  also: the W case ends with exit 5 and connects to nothing; the 12-17 case (a write from the board's folder, then
  `wait` from a sibling folder with no pointer) reaches the board. Each asserts where the waiter ends up.
- B. The nearer-pointer case, asserted on the printed line.

Both with mixed versions: a 0.35.3 `board.py` against the new server gives a record without the waiter's folder; the
new `board.py` against a 0.35.3 server waits as before, and D15 and D11 still work from `claude_ids.json`. The
first-line test reads the output while the waiter still runs (the line must be flushed).

**Recommendation.** A.

**Ruling.** Ruled 12-21: A.

### D24. Relaunching conversations after a restart

**Question.** After a shutdown every conversation is closed. What does wave 1 give the person to bring the sessions
back?

**Situation.** 12-20: the person asked how to relaunch the conversations from the board after shutting the computer
down, in the terminal or in VS Code. Today it is done by hand (1.2): the last id
per name from `claude_ids.json`; `claude --resume <id>` in the board's folder, or the VS Code panel's past
conversations opened in that folder; then "/river-board:board, work on the board as <name>". A resumed conversation
stays deaf until that message. A card is linked to a session only by its `owner`. `doctor` lists conversations with
their sightings but no resume command.

**Where it runs.** `board.py sessions` and a Sessions panel on the page, both reading the records (D1); the resume
command comes from the adapter (P1). The home session is listed first, marked as the one that reads the phone page
and pushes team notes (P7): until it is back with its waiter, phone replies are not read.

**Options.**

| | A: wave 1 as planned | **B: wave 1 + a relaunch list + Move to session** | C: also the board line at start now |
|---|---|---|---|
| After a reboot you see | each session's chip: info click with `claude --resume <id>` | the same, plus `board.py sessions` and a Sessions panel: one line per name with folder, last conversation and the resume command, the home session first | as B |
| Linking a card to a session | by asking a session to write `owner` | "Move to session" on any card (D3) | as B |
| A resumed conversation reconnects | at your first message | at your first message | on its own if the hook test shows a resume can wake it (D10) |
| Size | wave 1 as costed | wave 1 + about 40 / 40 lines | B + a scratch test + about 30 lines; touches hooks, which Roy wanted after wave 1 |
| Risk | none new | none new: reads files that exist | hook behaviour not yet verified |

Not in any option: the board starting or resuming a conversation itself; neither agent offers another process a way
to. A VS Code link that opens a given conversation is not verified; it would be checked first if a button is wanted.
The Codex resume command is not checked.

**Recommendation.** B. D3 moves from wave 2 into wave 1 with it.

**Ruling.** Ruled 12-21: B, with D3's card action in wave 1.

### Question for Roy

Did the subfolder hold a `.claude/board.json` before his waiter started there, and which version ran? No: today's
refusal covers his case (case S), and the incident row says so. Yes: it is a case W incident, and D15 B is its fix.

## Wave 2 decisions

### D21. The Stop hook outside the board's folder

**Question.** How do turns reach the board from a conversation started outside the board's folder?

**Situation.** A conversation started in a sibling worktree works on its card through `board.py --project`, and the
card's turns stay empty: the hooks look for a pointer only in their start folder (`board_folder_of`,
`board_hooks.py:68`), on purpose, so that conversations below a board that are not on it do not feed it.

**What changes.** The hook has the conversation id (`hook_session`, `agent_claude.py:207`): post when that id holds a
name on a board, found with D15's function. That lets in exactly the conversations that are on the board.
`board_folder_of` is the one place to change. About 10 lines.

**Recommendation.** A, in wave 2, before D9: without it, D9 marks every such conversation as missing its hook.

**Ruling.** Ruled 12-21: A.

### D22. A conversation that believes it listens

**Question.** How does a Claude Code conversation learn that its waiter is gone?

**Situation.** 12-16: `/reload-plugins` ended `river-board-mgmt`'s waiter; a VS Code restart ended every waiter.
Every update asks the person to type `/reload-plugins` in each session (the update dot). Three of the seven incidents
are a waiter that ended while the conversation went on. A Codex conversation has no waiter to lose. A woken
conversation starts its waiter again before it acts (`SKILL.md:159`), so at a turn end a waiter should be running,
and one missing is a fault.

**What changes.** The Stop hook already runs at every turn end (`stop`, `board_hooks.py:195`), and its input lists
the conversation's background tasks. For a Claude Code conversation the record knows, no `board.py wait` among them:
tell it to start one. The adapter reads the hook input, and a saved Stop hook input exists for tests
(`tests/fixtures/claude/stop_hook.json`). About 25 lines.

**Options.** **A. The Stop hook checks.** First, in a scratch project: what `background_tasks` holds for a waiter, and
that honouring `stop_hook_active` prevents a loop. B. Only the board line at start (D10).

**Recommendation.** A, after the test. It covers more incidents than D10, with the hook that exists.

**Ruling.** Ruled 12-21: A, after its scratch test.

### D10. Reconnecting after a restart (ruled A)

The Claude Code start hook gives a resumed or compacted conversation its board line: board, session, how to start the
waiter, its exit codes. It goes into `start()` of `board_hooks.py` (`board_hooks.py:166`), beside the Codex path that
already returns the board's status and waiting replies; for Claude Code `start()` returns nothing after the sighting
today (`board_hooks.py:178`). `source` is checked, so a fresh start is left alone. First a test in a scratch project:
that `source: resume` arrives, and whether `asyncRewake` exiting 2 wakes a resumed conversation that has no message,
or the output only adds context it reads at its next turn. Without the wake, the line is read at the next turn, which is also when D22 acts;
then D10 can move to later. A session whose tab was closed does not rejoin: `closedAt` on its record, not a
600-second mark in memory. Roy asked that hooks are relied on only after such a test.

### D23. Which version a restarted server runs

**Situation.** Case R, run on throwaway boards: the server ended while a waiter was connected; within seconds the
waiter started it again, from the folder of its own code. A waiter lives as long as its conversation, so after an
update the board's server can come back on the version of the oldest conversation still listening, until a command
from a current conversation replaces it. The update dot shows this case to the person ("installed X, the server runs
Y").

**What changes.** The waiter starts the installed version's server, which the server already finds
(`installed_version`, `board_server.py:403`). About 20 lines. Before any wave that changes a stored file. This step
prevents the case the dot shows.

It can stay in wave 2: an old server brought back after wave 1 writes no records, so D15 and D11 find nothing there
and behave as today. Records go missing; nothing is written wrong.

**Recommendation.** A, in wave 2.

**Ruling.** Ruled 12-21: A.

### D3. Moving a card

"Move to session" works for any card. Move under changes a card's number and parent; it keeps the owner, except a
team note's card and its children, which take the parent's owner, so the note shows in that card's session tab
(`board_cards.py:104`; "Take it under a card", `board_team.py:988`). `owner` stays local (P5), so a move never reaches
the hub.

- **A.** "Move to session" on the card writes an answered item of kind `moved`, so the new owner's waiter wakes for it
  (a waiter wakes on an unread reply of a card it owns; a moved card with nothing unread wakes nobody); a Codex owner
  gets it from its next hook. The tab close offers the same for its open cards: wave 2, when its incident comes;
  archiving is reversible today. The card action is in wave 1, by D24 B.
- B. A two-step move with a handoff from the old owner. Stalls when the old owner is not running.

### D9. A conversation without the plugin's hook (ruled: detect it)

`doctor` already detects it: a conversation whose start or stop hook was not seen gets "not seen for this session"
and the fix ("type /reload-plugins" for a Claude Code session already running at install or update)
(`seen_line`, `board_doctor.py:123`; `hook_fix`, `board_doctor.py:111`). It counts any sighting as a start, for a
conversation that started before the server saw it (`board_doctor.py:140`). What is left is showing that finding per
session on the page, as a mark on the record beside "not listening". Last in wave 2, after D21.

## Later decisions

### D2. One conversation, several names (ruled B, re-confirmed 12-21)

Situation: 12-16 13:32 (D1). Refuse a second name for a conversation that holds one: its waiter ends with "this
conversation is X on this board". Built with moving cards (D3), so a person who wants both sets of cards moves them.
Wave 1 shows it; refusing it waits. A related gap: a waiter ends at every wake, so between the wake and its restart
(seconds, because the restart comes before acting) the name is free and another conversation can take it; the
holder's restart is then the one refused.

### D7. `/board` with no name

Situation: conversations that never named themselves all act as the home session. **A.** A held home name makes the
skill ask at once, offering the conversation's title; no silent claim, no 15-second wait. B: always ask. C: name it
automatically. The home name also reads the phone page and pushes team notes (P7), so a wrong holder misroutes those
too.

### D4. Forking a card's work

**A.** The card shows `claude --resume <id> --fork-session -n <name>` and a first message with the board folder and
the name, because a fork gets a new id. B: document it only.

### D5. Sub-cards

A topic put to the person is one decision item (`topics.md`). Side work under a card is a sub-card. Most of this
decision is built: sub-cards show as chips on their parent, spin-offs are numbered under their card, Move under, a
plain parent keeps `lastSub` so no label is given twice, a family stays together in the list, and ← and → on the grip
move a card out and under, keeping its old label when it returns. What remains: a sub-card owned by another session
than its parent, whose waiter wakes for it and where its chip shows. **A.** Decide it with D3. B: nothing.

**Roy.** Proposed topic cards in place of a topic as one item: a topic stays one decision item, and side work is
sub-cards. Sub-cards across sessions: not now.

### D6. Folder and memory

A conversation's memory is the agent's, per folder; the board does not copy it. The record holds the folder the hook
or waiter ran in.

### D8. A busy session (ruled C)

The session keeps its turns short and hands long work to an agent. A woken session starts its waiter again before it
acts (`SKILL.md:159`), so it listens during the turn; what is left is a long tool call during which a reply waits for
the session to notice the waiter ended. Roy proposed a busy state in place of "not listening": the mark stays; a busy state
is not now.

### D12. Machine registry

The lookup of D15 and D11 and the sessions list of D24 work from each board's own records and the existing boards
registry, so waves 1 and 2 need no machine sessions registry; a per-board file also disappears with its board.
**A**, later: `sessions/` beside `boards/`, only if binding first comes back.

### D13. One server per board

**A.** As today. One server for the machine fixes none of the incidents.

### D14. New versions in running conversations

**A**, later, on top of auto-update and the update dot: one launcher per home, outside the cache, finds the code to
run from a code record that follows the newest installed version unless pinned (`install --from <folder>`: a clone, a
rollback, a test). Code is told apart by folder, not by version number; a target that fails to import falls back
loudly. B: as today.

**Roy.** Proposed the launcher in place of the plugin-cache install: auto-update and the update dot stay the
delivery, and the launcher waits for its incident. The bug that is real today is D23.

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
| A record per conversation id beside `claude_ids.json` | 1 | Server-written only; `claude_ids.json` removed after D23 |
| One read of a few small files per command | 1 | Only commands without `--project` and with a conversation id; no server started, no request |
| One refusal the first time a conversation uses a second board, a scratch test board included | 1 | The message gives both commands; with `--project` it is not refused there again |
| A first wrong board is not caught | 1 | The first line and the "not listening" mark |
| Sessions list and Move to session | 1 with D24 B | Reads files that exist; one new command |
| Scratch tests before D22 and D10 | 2 | Fifteen minutes each; the results written into the decision |
| Launcher, record, pin | later | Built only with its incident |

## Build and test

- Each wave: a worktree cut from Roy's latest main, one pull request with its CHANGELOG lines and version bump,
  `tests/test_board.py` (server, waiter, page under node), and a check on throwaway boards in a scratch folder with
  `RIVER_BOARD_HOME` set there.
- The live board runs from the clone's main; no wave is tried on it before its pull request is merged.
- Unit baseline on the branch at fc1f581 (0.34.0 merged): 590 tests, OK, 1 skipped (271 s).

| Decision | Test that would catch a regression |
|---|---|
| D1 | Waiters connect as X with id C, then with id D: the record holds D, the previous id C and since when; snapshot and mirror hold no record; an id outside the pattern is refused |
| D1 hooks | A start sighting from a Codex hook input names the folder's session; a later Claude Code waiter under another name replaces it for that id |
| D1 page | Two names with one id: both chips carry the mark; the page and `doctor` give the same "not listening" answer for one last-heard time |
| D15 | The W case ends with exit 5, for `wait` and for `batch`, connects to nothing and records or writes nothing on Inner; `--project` to either board passes; a conversation recorded on both passes; no id passes |
| D11 | The 12-17 case reaches the one recorded board and prints the line; two recorded boards and no pointer lists both |
| D15 first line | Read while the waiter still runs |
| D24 | `board.py sessions` lists the home session first, then each name with folder, last conversation and the adapter's resume command; "Move to session" wakes the new owner's waiter |
| Mixed versions | 0.35.3 `board.py` against the new server; the new `board.py` against a 0.35.3 server |
| D21, D22, D10, D23 (wave 2) | Each with its saved hook input or its killed server, as named in the decision |

## Open questions

1. Roy: did his subfolder hold a pointer, and which version ran? (decides whether case W has an incident yet)
2. Does the id survive a compaction? `SessionStart` fires with `compact`; a one-minute check before wave 2.
3. What does `background_tasks` hold for a waiter, and does `asyncRewake` wake a resumed idle conversation? (D22, D10)
4. Why did `/reload-plugins` end a waiter on 12-16 and not on 12-17?
5. What is Codex's command to resume an interactive conversation by id? (D24; `codex exec resume <id>` is the headless
   one)
6. Is there a VS Code link that opens a given Claude Code conversation? (D24, if a button is wanted)
7. A second Codex session in the same folder ("work on the board as <name>") has no waiter to carry its name, so
   it would be recorded under the folder's session name. How does it get its own name? (D1)
