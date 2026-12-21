# Roy's 0.34.3 to 0.35.3 (and our 0.34.1, 0.34.2): what they mean for the session-aware board

Read on 2026-12-21 from the W9 worktree at aecf87c (Roy's main 663b4c1 merged; plugin 0.35.3), diff from 1df7df8.
Line numbers are at aecf87c, under `plugins/river-board/skills/board/` unless a path says otherwise.

## What the releases brought

| Release | What | Files |
|---|---|---|
| 0.34.1, 0.34.2 (ours) | topics.md layout for several topics; `board.py` replaces session times more than 2 minutes ahead | `topics.md`, `board.py` |
| 0.34.3 | Team: replies bring the tracking card back; "Take it under a card" and Move under give a team note's card that card's owner; team notes push to the phone once through the home session | `board_team.py:988`, `board_cards.py:68`, `board.py:769` |
| 0.35.0 | The phone page with replies, read by the home session on a schedule; page presence; the waiter restarts before the session acts; `doctor` drops two false problems | `board_phone.py` (new), `board.py`, `board_server.py`, `board_doctor.py`, `SKILL.md` |
| 0.35.1 to 0.35.3 | Phone page read times, two replies to one ask, a Sent group, sounds | `board_phone.py`, `mirror_page.html` |

Unchanged: `board_hooks.py`, `agent.py`, `agent_claude.py`, `agent_codex.py`, `hooks/hooks.json`, `river_hub.py`, and
the board lookup (`find_project` `board.py:2202`, `board_project` `board.py:2218`, no diff lines).

## Principles, new or changed

| # | Principle | Evidence |
|---|---|---|
| P2 changed | A Claude Code waiter is started again before the session acts on a wake ("stamp `seenAt` ..., start the waiter again, then act"), so it runs during the turn. "A busy conversation has no waiter until its turn ends" (note 1.2) no longer holds | `SKILL.md:159` |
| P4 nuance | The server now keeps two liveness maps in memory: page presence (180 s) and when each name's waiter was last heard. Still no judgment of card content | `board_server.py:62`, `:457`, `:705`, `:725`, `:732` |
| P7 new | The home session (the pointer's `session`) does the board-wide work: compact, team note pushes, the mirror wish, phone page reads. Only its waiter wakes for them, and only it may read the phone page | `board_server.py:768`; `board.py:747`, `:769`, `:781`, `:720`; `board.py:1568`; `SKILL.md:149-158` |
| P1, P3, P5, P6 | Hold. The phone page is left out of the Codex skill (no artifact tools) | `codex/skill_preface.md:21-26` |

## Where the design is affected, and the gaps

| Design item | Verdict | Today on 0.35.3 | Gap or consequence |
|---|---|---|---|
| O1, D15, D11, D21 | unchanged | Lookup and hooks have no diff | As before. Case W also stops phone reads and team pushes when the home name's waiter lands on another board |
| O2, D1 | changed premise | Server keeps `waiter_heard[name]` at each waiter close, in memory (`board_server.py:705`); `doctor` reports a waiter heard in the last 5 min as "between replies", info (`board_doctor.py:26`, `:160-175`). The page marks "not listening" after 1 min without a waiter (10 with a running card) (`SKILL.md:178`) | Part of the record's waiter times exists, lost on restart. Two "not listening" rules now differ (5 min in doctor, 1 or 10 min on the page); D1's marks need one |
| O3, D24 | changed premise | Phone replies are read, and team notes pushed, only by the home session's waiter wakes (`board.py:720`, `:769`); another session is refused (`board.py:1568`) | After a restart nothing reads phone replies until the home conversation is back with its waiter. Raises the home session's place in the relaunch list |
| O4, D3 | new conflict | Move under, and Take it under a card, give a team note's card and its children the parent's owner (`board_cards.py:104`); other cards keep theirs (`SKILL.md:223`) | The note's "Move under changes the number, not the owner" (D3, 2.5 stage 9) is wrong for team-note cards. "Move to session" stays a separate action |
| D5 | built in part | Team-note sub-cards follow their parent's session (`board_cards.py:68`) | A precedent for "sub-cards follow the parent"; other sub-cards across sessions unchanged |
| D8 (ruled C) | built in part | The waiter runs while the session acts (`SKILL.md:159`) | "Listening during a turn" is now the skill's flow; what is left is a long turn whose waiter ended at a wake it has not restarted from |
| D22 | changed premise | Same restart order | At turn end a waiter should now be running, so "no `board.py wait` in `background_tasks`" is a cleaner fault signal. The test is still needed |
| D9 | changed premise | `doctor` counts any sighting as a start (`board_doctor.py:140`) and advises starting the server only when it does not answer (`:111`) | Fewer false problems to show; still not per session on the page |
| D19 | unchanged, margin smaller | "any other error ... start it again" (`SKILL.md:166`). The skill is 95.6 KB; "Wake-up" ends at byte 17,869 | Still inside the ~20 KB kept after a compaction, about 2 KB left for D19's lines |
| D7 | stakes higher | The home name carries P7's duties | A home name held by the wrong conversation now also misroutes phone reads and team pushes |
| D10, D14, D23, D2, D4, D6, D12, D13, D16, D17, D18, D20, O5, O6 | unchanged | No diff in their code paths | D20's mixed-version test names 0.35.3 in place of 0.34.0 |

## Recommendations that change

No recommendation flips. D15 B, D11 B, D1 A, D19 A, D20 A and D24 B stand. Refinements:

1. D24 B: list the home session first in the sessions list and `board.py sessions`, marked as the one that reads the
   phone page and pushes team notes.
2. D1 A: the record keeps the waiter's last-heard time on disk (the server's `waiter_heard` is memory only), and its
   "not listening" mark uses one rule with `doctor`'s "between replies". Which rule is a design question.
3. D3: restate as "Move to session" for any card; Move under already moves a team note's card to the parent's session.
4. Objectives: O3 could name the home session ("the home session first: phone reads and team pushes wait on it"). A
   proposal for the operator, not a change.

The note `session-aware-board.md` needs these factual updates: 1.2 (waiter during a turn), 2.5 stage 9 and D3 (Move
under and owner), 2.8 (skill 95.6 KB), and line references (`find_project` now `board.py:2202`, `claude_session`
`board.py:857`).
