Measured-cause step complete for post-Odott1. OTel named-cohort acceptances: 0/1 -> 0/1. No production change.

P0xa81 bytes 41 0f b6 77 23 encode an 8-bit memory load at offset 35, zero-extended to ESI and RSI. There is no add instruction. The divisor range is 0..255 at P0xa95 DIV RSI and P0xbca DIV ESI. The dividend-width branch preserves that divisor. Zero remains a permitted input and causes the native architectural division fault.

The retained B at 123f142fa3 stays refused at B2896 (791 processed instructions). Zero generations, comparisons, loads and claims. Instruction bytes and object hashes are in evidence.json; retained verdict provenance is in records.json. The inspection worktree is dropped without production edits; this receipt is committed separately through the shared receipt helper.

Exact next step: preserve this retained verdict in the coordinator census, then select a different still-refused compiler problem. For any future work on this divisor, start from evidence.json and records.json and establish a nonzero input contract before considering a lowering change. Blocker to an acceptance change: the ordinary schema permits zero. Running jobs: none. Active claims: none. Raw output: /workspaces/kprog-raw/xscalarmem19/.
