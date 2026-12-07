aframe311: measured residual-region mismatch; candidate generation running.

Candidate 44205744ae: Select measured residual region after native source-fact lowering (production, not landed).
Predecessor receipt 9fb03bc9ef: Record arm64 stack-source frames and first verdict.

B at 65d9090bd8 refused at B1993 / P+0x90 after 1031 processed; frames 480/16 B, rounded chain 512 B. B at 7049ffee62 refused at B144708 / P+0x5d40 after 5120 processed. The retained refusal was summarized once; no retained B was regenerated or reloaded.
B at 047d21e4fb has frames 656/56 B and rounded chain 736 B; it remains unloaded. Main allocation/spill bytes: 326/152 -> 367/284. Helper allocation/spill bytes: 0/16 -> 8/44. The 128-byte capture has 22 fields; the helper grew from 289 to 4521 bytecode instructions. First frame access beyond 512 B is B26795 at fp-520, mapped to P+0x518.

The same native byte store now maps to source line 109271, block cond.false2891254.i.i (previously line 108511, cond.false2900659.i.i). Candidate 44205744ae includes that measured block in optional region selection and preserves the predecessor's native source facts, payloads, tags and flags. Source-fact checks and Python syntax checks passed.

Counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.

Generation PID 1569976; follow-through PID 1569977. Expected generation finish 2026-12-07T13:31:24.459754+00:00; follow-through finish 2026-12-07T13:41:24.459754+00:00. Output: /workspaces/kprog-raw/aframe311. Worktree TTL ends about 16:05Z.

Exact next step: Read completion.json and final-receipt-commit.log after follow-through exits. Complete only a missing step. Retain every indexed verdict and claim. On acceptance check that wt.sh land completed; on refusal use refusal-mapping.json; above 512 B use diagnostic frame evidence and keep B unloaded.
