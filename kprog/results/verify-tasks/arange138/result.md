Candidate work is implemented and committed; first-load followthrough is running. No new verdict yet, and no landing.

Production commits:
- ef901cabe7 — Preserve native copy bounds in exact counted-loop lowering (restores 21f5b3be1e delta).
- 28dd46957a — Keep discarded-register forms outside counted copy matching.

Focused checks: all lengths 0..4095 match native trip counts/final comparison operands; both native streams render; four negative variants per representative exclude the target exact rewrite.

Counts before -> current: Tetragon 0/17 -> 0/17; Tracee 1/6 -> 1/6. No new census.

Background jobs: generation PID 63542; followthrough PID 68276. Raw output: /workspaces/kprog-raw/arange138/. Expected final generation/comparison/dispatch by about 2026-12-06T14:30Z; Spark finish depends on relay dispatch and checker completion. Followthrough records final-generation-exit.txt, comparison-exit.txt, submission-exit.txt, jobs.json and worktree-drop-exit.txt. Spark jobs are relay arange138-11.sh / arange138-12.sh, with worker PIDs in /home/yunwei37/kprog-verify/arange138-load/worker.pid. The upload service PID will be in load-server.pid.

Exact next step: read those exit files, candidate-comparison.json, load-records.json, relay responses and every submitted phase's *-collect.done, *-collect.log and *-verdicts.json. If an uploaded archive lacks a completed collection, collect it without another load. Summarize every new checker log with vlog.py. On a named gain restore ef901cabe7 and 28dd46957a onto current master with independent changes preserved, then wt.sh land; otherwise record the exact refusal instruction and continue from its measured cause. Verify the saved worktree-drop status before creating another worktree. Stop the upload service after all jobs are collected, checking its PID command first.

Blocker at handoff: only the running generation/load dependency. No infrastructure blocker. Retained B are compared/indexed before a first load; existing acceptances are untouched.
