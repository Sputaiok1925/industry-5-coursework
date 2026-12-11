# LU7 Assignment 1 — Single-cell inspection pilot

This is the working Gantt and Kanban plan for a proposed six-week pilot.
Testing starts with one packaging cell and the inspection policy from
[LU6 Assignment 2](../lu6-ethical-ai/). Production decisions stay with operators.

## Gantt schedule

| Work | W1 | W2 | W3 | W4 | W5 | W6 | Checkpoint |
|---|---|---|---|---|---|---|---|
| Kickoff and baseline | ■ | | | | | | Agree on pilot scope and criteria |
| Sprint 1: offline checks | | ■ | ■ | | | | Check replay, review and manual fallback |
| Sprint 2: shadow evaluation | | | | ■ | ■ | | Review evidence from both finishes |
| Monitor risks, progress and feedback | | ■ | ■ | ■ | ■ | | Review once a week |
| Closure and handover | | | | | | ■ | Record the go/no-go decision |

Sprint 2 starts on the line only after the quality lead confirms fallback,
operator training and access to a candidate model, and the privacy contact
clears the setup. Otherwise use offline demonstrations, retain manual
inspection and record a no-go for any wider trial.

## Kanban board at kickoff

| Backlog | Ready | In progress (max 2) | Review | Done |
|---|---|---|---|---|
| P3 Shadow evaluation; P4 Handover | P1 Scope and baseline; P2 Replay and fallback | — | — | — |

Update the board during the check-in. Move a card to Done when the owner has
recorded the evidence and the reviewer has accepted it. At each sprint end,
demonstrate the result and agree on one improvement in the retrospective.

## Reuse the demo

From the repository root, run `python lu6-ethical-ai/inspection_demo.py`.
The synthetic glossy cohort misses 6% of defects, versus 1% for matte,
and triggers the manual-only recommendation. This is a demonstration of
the decision policy. A live shadow evaluation requires an approved model
and labelled evidence from the plant.
