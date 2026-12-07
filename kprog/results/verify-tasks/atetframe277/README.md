atetframe277: preserve unsigned source intervals across neutral instructions.

Commits:
8bb0eec15e — Retain bounded word-copy candidate dependencies (saved eb991b3d05 source).
1f185643f8 — Preserve unsigned compare intervals across neutral native instructions (21 analysis lines changed, two interval/copy test files and freeze evidence; word-copy maximum includes 4096).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Previous candidate eb991b3d05 produced the same B as 14e30a9f47: retained refused verdict, 16,777,217 processed instructions, frame 472 B, first refusal B15011. B15011 maps to LDP X30/X19 from SP with post-increment 16 (source line 4824). The retained verdict was summarized once with vlog.py and received no new claim or load.
Measured cause: at P0x157c, CMP W2,#4096 precedes a neutral STR at P0x1580 and B.LS at P0x1584. The previous adjacent-only analysis retained W1 maximum 4294967295 at the word-copy entry P0x1980. The updated analysis preserves maximum 4096 in all four native call contexts. Source-state records before and after accompany this receipt.
The analysis crosses only neutral stores, NOPs and independent moves; compared-register changes, memory writeback, flag writes and alternate entries stop reuse. Ordered copy operations, overlap, register values and CMP flags remain native. All 38 focused tests pass, including 32,776 ordered-copy cases through the 4096 endpoint. No runtime refusal is added.

State: generation-and-completion-running; error: None.
Source commit: 1f185643f83f5b74c5d4bff7347fc7ee49e8405e.
Candidate frame: pending B; instruction slots: pending.
Comparison summary: [].
Candidate verdict: pending.
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.

Exact next step: Read complete.json after completion exits. The detached driver finishes generation, frame measurement, bsame comparison, one vindex claim, one reserved 16 GiB Spark load, indexing and mapping, then lands an acceptance or saves and drops the candidate. If output is incomplete, finish only that missing step.
Background PIDs: {"generate": "1218954", "completion": "1219806"}. Outputs: /workspaces/kprog-raw/atetframe277. Generation started 2026-12-07T06:02:21.745932+00:00; expected within ten minutes, followed by the first Spark load within 5–15 minutes of dispatch. Completion has a 35-minute deadline. Task worktree /var/tmp/kprog-worktrees/kprog-atetframe277 is removed by completion after landing or saving. Generation alone has a 6 GiB limit; the Spark guest has 16 GiB. Transfer uses the current pod address and port 57277.
Blockers: no landed acceptance for the named request.
