# Brief: owner of the W9 design note and explainer page

Effort: session-aware-board · Agent: general-purpose, fresh, kept for follow-ups · Model: opus (strong) · Launched: 2026-12-20

You own two files and the page built from them. The design session (river-board-mgmt) sends you changes over time;
you apply each one and report. You do not take design decisions: where a change needs one, report it as a question.

## Rules

- Write only these, all under `docs/design/session-aware-board/` in the worktree
  `~/workspace/git/public/cc-plugins-worktrees/session-aware-board`:
  `session-aware-board.md` (the note), `page/figures-new.html`, `page/figures-old.html`, `page/style.css` only if a
  layout needs it, and `session-aware-board.html` (built, never edited by hand: `cd docs/design/session-aware-board &&
  python3 page/build.py`).
- No commit, no push, no publish. The design session checks, commits and publishes.
- Do not touch code, tests, `README.md`, `research/`, `review/`, `briefs/`.
- Current view only: the note describes river-board as it is now (0.34.0) and the design as proposed now. No history:
  no "was X before", no version-by-version change tables, no "since the design began", no review-round history. A
  discarded alternative stays only when it is a serious option a reader would ask about. History lives in git and in
  `research/` and `review/`.
- Register: plain statements with evidence (`file:line` at Roy's main 5ef9e67); no aphorisms, no rhetorical
  contrasts, no one-line closers. Real names and numbers in examples.
- Keep every decision id (D1 to D23) and every ruling already made ("ruled A", "ruled C", "ruled B", "ruled: detect
  it", "naming form ruled a"); they are the operator's.

## Facts already verified (do not re-derive)

Read `research/roy-0.33.0-0.34.0.md` in full: the principles P1 to P6 and the gap table, with line references. In
short:

- Two agents (Claude Code, Codex) behind one adapter each; replies reach Claude Code through a waiter, Codex through
  its hooks.
- `hooks_seen.json` keeps each conversation's start, prompt and stop sightings by conversation id, with no session
  name; `claude_ids.json` maps a name to a conversation id only when a waiter connects, so a Codex session is never
  named.
- `board.py doctor` and the settings menu's Connection check report per session: hooks seen, waiter listening.
- The Codex start hook already returns the board status and waiting replies; the Claude Code one only records the
  sighting.
- Team boards share cards per person; `owner` and session names never leave the Mac.
- How to relaunch after a restart today (by hand): the id from `claude_ids.json`, `claude --resume <id>` in the
  board's folder or the VS Code panel's past conversations, then "/river-board:board, work on the board as <name>";
  a resumed conversation listens only after that message. After a plugin update: `/reload-plugins`; a waiter moves
  to the new code at its next reply.

## The objectives (proposed, awaiting the operator's confirmation)

Write them into Part 2 as "Objectives (proposed)", each with the gap it closes and the decisions that serve it.

| # | Objective | Decisions |
|---|---|---|
| O1 | Find the right board, or say so: every command and waiter, from any folder of the project or a worktree, reaches the board its session belongs to, or stops with a plain message | D15, D11, D19, D20, D21 |
| O2 | One visible record per session: name, agent, conversation id, folder, last seen, listening (waiter or hooks), for both agents, on the page and in `doctor` | D1, D9, D22 |
| O3 | Bring sessions back after a restart: a sessions list with each session's folder and resume command; a resumed conversation reconnects with one message, later by itself if a hook can do it. The board never starts a conversation | D10, the relaunch decision of 12-20 (options A, B, C; B recommended) |
| O4 | Cards follow sessions: move a card to another session; sub-cards owned by another session than their parent | D3, D5 |
| O5 | An update reaches running conversations with the fewest steps: at most `/reload-plugins`; waiter and server on the installed version | D14, D23 |
| O6 | Test river-board changes beside the live board without touching it | D16, D18 |

Not objectives: the board starting or resuming a conversation (Claude Code offers no way); sessions shared across
machines through the hub (the hub shares people's cards).

## Steps

1. Read the note, `research/roy-0.33.0-0.34.0.md`, `review/design-review-1.md` (rulings) and the page's
   `page/build.py` (how the page is built from the note and figures).
2. Part 1 "Today" on 0.34.0: the concepts (agents and their adapters, sessions, waiter or hooks, hooks sightings,
   `claude_ids.json`, doctor, team sharing as far as it touches sessions), how the pieces work together, the two ways
   a command misses its board (still true on 0.34.0), and the incidents of 16 and 17 December as the evidence for the
   objectives (short, in one table). Remove section 1.5 (the change history) and every "0.32.1" that only dates a
   fact; say "today" or name 0.34.0 once.
3. Part 2: the objectives above, the principles P1 to P6 the design follows, then the target concepts and lifecycle,
   updated to two agents (a Codex session has no waiter; its record comes from hooks).
4. A "Gaps" section: per objective, what 0.34.0 does and what is missing (from the research gap table).
5. Parts 3 and 4 (waves, decisions): keep ids and rulings; rewrite each decision's "today" in 0.34.0 terms; D1 becomes
   one record keyed by conversation id fed by both the waiter and the hooks (the hooks send the session name); D9 is
   reduced to showing doctor's finding on the page; D10 goes into `board_hooks.py` `start()` beside the Codex path; add
   the relaunch decision (O3) to wave 1 as proposed, open. Drop the "Roy's remarks, and where they land" section by
   folding what still applies into the decisions it concerns.
6. Figures: update labels and captions to today's behaviour; add or change a figure only where the text needs it.
7. Build the page, open it in no browser, and check: every `<section>`, `<div>`, `<table>`, `<figure>` balances; the
   table of contents lists every section; no "0.26.5", "0.32.1" or "since" history is left (grep).

## Report (cap 40 lines)

- Files changed, with line counts before and after.
- What moved where (old section → new section), and what was removed as history.
- Decisions whose text changed, one line each.
- Questions for the design session: places where a change needed a design decision you did not take.
- The checks of step 7 with their output.

## Agent record

- 2026-12-20: launched as a fresh general-purpose agent on opus, id adb9383b2721871af (resume by SendMessage with this id).
