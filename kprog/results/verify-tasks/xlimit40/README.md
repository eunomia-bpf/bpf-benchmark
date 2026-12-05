# xlimit40 byte-copy iterator lowering

Candidate commit: 0c70977698. Production changes: 46 added / 18 removed lines in kprog/verifier_shaping.py and kprog/x86/verifier_shaping.h; freeze ledger: 2 added lines. Candidate saved at /workspaces/kprog-raw/worktrees-saved/kprog-xlimit40-20261205T161800Z; worktree removed without landing.

Named cohort: Tracee post-g3rXmG, 0 accepted / 1 refused before; retained cohort remains 0 accepted / 1 refused at this snapshot. New candidate status: refused, phase: complete, snapshot 2026-12-05T16:16:59.367283+00:00. Other applications: zero generation and zero loads; full application totals remain with the coordinator census. Earlier a2447bcd18 B remains refused at B111963, 16,777,217 processed instructions, rounded call chain 480 B.

The completed xlimit39 diagnostic records B155748 5,269 visits, B155749 5,267, B155766 and B155767 4,981 each. B155748 samples have R6=0 or 1, with distinct iterator reference IDs. R1/R10 pointer offsets in the listed cleanup samples remain fp0/fp-16; reference IDs alone do not establish offset variation. The helper maps to 17 P call sites in trace_exec_binprm at native-helpers.h:250. See cause.md for addresses and exact instruction evidence.

The candidate keeps the unsigned iterator range, per-byte recovered read, ordered store, early zero-byte exit and encoded count/last-byte result. It expresses iterator next and cleanup explicitly, eliminating the macro condition boolean merge. Design sentence: I maps native semantics to the same typed eBPF operations without inserted checks.

Validation: Python syntax check passed. The driver generates only post-g3rXmG from this worktree, checks the rounded call chain, compares with xlimit38 B using bsame.py, claims the shared index before a first changed-B load, and adds its verdict. A same B or retained index verdict stops before loading. Generation alone has the 6 GB limit; guest loads run outside it.

Raw outputs: /workspaces/kprog-raw/xlimit40/. The verification tool commit is the source_commit in candidate-state.json; candidate-load-identity.json records the launcher and guest helper hashes if a load occurs.

Final result: B at 0c70977698 differs from the retained B (rel .rel.text sec .text). One claimed load refused at B144684 after 16,777,217 processed instructions. Guest exit 0; claim exit 1; index add exit 0. Main frame 440 B, helper 32 B, rounded chain 480 B. B at a2447bcd18 keeps its separate recorded refusal. No production landing occurred. Raw driver exit 0. No task process remains.
