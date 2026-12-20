# Session-aware river board

Status: **bootstrapped**
Branch: `feat/river-board-sessions` (fork `aviad-sela/cc-plugins`, started on Roy's `upstream/main` at 591ddb1, river-board 0.26.5; main merged in up to 5ef9e67, 0.34.0) · Worktree: `cc-plugins-worktrees/session-aware-board` · Target repo: `cc-plugins`
Reviewer: a Fable design-review agent (round 1 in `review/design-review-1.md`; a wave consultation pending as `review/consult-waves.md`)

## What this is

Conversations on a river board lose their connection to it: a waiter that a `/reload-plugins` or a VS Code restart ended, a conversation that started a second, empty board because its shell sat in a subfolder (llm-evalutors on 2026-12-17 missed two replies for 51 minutes), a name taken by the wrong conversation. Today the board is found from the shell's folder, the code from the folder the skill was loaded from, and listening depends on a background task the conversation can lose. This effort designs how a board knows which conversation is behind each session name and how a conversation finds its board again, in waves small enough to go to Roy as separate PRs. Roy's review split the work: wave 1 records the conversation behind each session name and makes the waiter say which board it listens on; later waves come back only with the incidents that need them.

## Folder map

| Path | Stage | What it holds |
|---|---|---|
| `session-aware-board.md` | draft | The design note, owned by the agent of `briefs/artifact-owner.md`: Part 1 today (0.34.0), Part 2 objectives O1–O6 (proposed), gaps, principles P1–P6 and the target, Part 3 waves, Part 4 decisions D1–D24 (wave 1: D1, D11, D15, D19, D20, D24). Stage 1 takes its facts into `research/`, Stage 2 its design into `analyze/`; it is then removed. |
| `session-aware-board.html` | draft | The explainer page (artifact `5ab0faee-b38f-4b8b-ac0e-b50989c01f67`), built from the note by `python3 page/build.py` in this folder. |
| `page/` | draft | `build.py`, `style.css` and the figures (`figures-*.html`) the page is built from. |
| `briefs/` | all | `artifact-owner.md`: the brief of the agent that owns the note and the page, with its id for follow-ups. |
| `research/` | 1 | `roy-0.27.2-to-0.31.0.md` (Roy's releases of 12-17) and `roy-0.33.0-0.34.0.md` (0.33.0 and 0.34.0: principles P1–P6 and the gaps per design item). Stage 1 proper not started: the code paths, Claude Code facts the design leans on, the incidents with their evidence. |
| `analyze/` | 2 | Not started: use cases, alternatives (D1–D23 as `S-<n>`), spec, seams, examples. |
| `plan.md` · `progress.md` · `tasks/` | 3 | Not started. |
| `progress/` | 4 | Validation logs. |
| `review/` | all | `design-review-1.md` (28 findings R1–R28, questions Q1–Q5, ruled 2026-12-17); `consult-waves.md` (which items go in which wave, binding first or not; its runs repeated by the design session). |
| `requests/` · `lessons.md` | all | Not started. |

## A fresh session reads, in order

1. this file
2. `session-aware-board.md` (until `analyze/README.md` exists, then that file's register)
3. `review/design-review-1.md` and `review/consult-waves.md`

## Launchers

| Launcher | Runbook | Parameters |
|---|---|---|
| Unit tests | `plugins/river-board/README.md` (files table) | `python3 -m unittest discover -s tests`, run from `plugins/river-board/`; baseline at fc1f581 (0.34.0): 590 tests, OK, 1 skipped (271 s, Python 3.12.7) |
| Test board | none yet; the design's instance naming (D18) defines it | a separate project folder and session names, never the live board in `ops/indigo-platform` |
