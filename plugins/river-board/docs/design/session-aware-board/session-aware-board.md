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

Claude Code already offers what a move or a fork needs: `claude --resume <id>` continues a conversation,
`--fork-session` makes a new conversation from it, and `-n <name>` gives a conversation a display name.

## Model

```
session (one Claude conversation: id, name, folder, title)
  └── card (owner = session name)
        └── topic card (parent = card id), can be raised to a top-level card
```

A session owns many cards. Its context spans exactly the cards it owns. Moving a card moves its replies, and the new
owner reads the card's transcript and saved turns to pick up its context.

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
  remedy on the "not listening" mark).
- Each comes with server and page tests in `tests/test_board.py`, run under node as the page tests are, and a check
  on a throwaway board in a scratch folder with two Claude conversations.
- The skill (`SKILL.md`) changes in the same pull request as the behaviour it describes.

## Open questions

1. Should a card's move wake the *old* owner too, so it stops acting on the card mid-turn?
2. Should `sessions` documents expire when a conversation has not connected for a long time?
3. Does Roy want this upstream, or as a fork-only feature?
