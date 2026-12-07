aframe315: generation and automatic follow-through running at 2026-12-07 15:08:32Z.

Measured cause: after helper inlining, SROA and EarlyCSE, only one matching native source origin remains in do.body2887972.i.i, behind the first instruction. The entry-only selector therefore finds no focus. The repaired selector examines surviving instructions throughout each block and retains the final matching block. The repeated-origin fixture passes with an unannotated prefix, renamed blocks, shallow chains and absent origins. Native semantics, flags and helper layout are preserved.

Candidate commits (unlanded):
ba172398b56eb466619a357cbde3b6f01a2ee939 Match surviving native source origins within region blocks
b8ac1eab97ec09ba90d589464a210525edc73f8c Select the residual projection for repeated native source origins
e98b89cf0a34d933b80ac8bd76e2c89391bd25c5 Compact immutable fields in final native helper captures

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B, rounded chain 512 B. Candidate 3e946a7aa3 has frames 696/48 B, rounded chain 768 B, and stayed unloaded. Its main allocation/spill totals are 423/268 B versus 326/144 B; the added capture.compact allocation occupies 128 B. allocation-difference.json records individual allocation identities, sizes and accesses.

Counts before -> after at this handoff: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1; arm64 275/349 -> 275/349. Pending B has no verdict yet.

Driver PID 1686699; child process snapshot in running-processes.json. Expected finish by 2026-12-07 15:28:32Z. Raw output: /workspaces/kprog-raw/aframe315/driver.log, generated/, new-frames.log, comparison.txt, completion.json and followthrough.log. Transport uses the observed pod address in transport.json.

Exact next step: read completion.json after the driver exits. The driver measures frames, records differing objects and source mappings, compares B with bsame.py, then claims only changed B whose rounded chain fits 512 B. It loads a reserved B once on spark1, summarizes the load with vlog.py, indexes it, lands an acceptance or saves/drops other candidates, and commits the final receipt. If interrupted, finish only the missing step without repeating a claim or load; preserve indexed verdicts. For a refusal, compare its instruction/native mapping and processed count with B21960 / P+0xcb0 / 5,057. For a chain above 512 B, use the new frame-object-comparison.json before another candidate.
