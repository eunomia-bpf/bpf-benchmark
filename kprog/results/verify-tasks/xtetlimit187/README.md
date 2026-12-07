# xtetlimit187: affine initialization and publication evidence

The requested affine-state implementation remains unfinished. No new endpoint rewrite was added and no production change was landed. Candidate 85e0ff8bdd and its prerequisite chain were restored on master 39ad3c4a8e as six unlanded commits ending at 5e05f2732a.

The restored candidate generated post-13aOPX in 311.0 seconds. bsame printed `different: btf rel .relkprobe/trusted sec .text sec kprobe/trusted` against xtetlimit185's retained candidate. One claim reserved the bytecode and one stock-checker load refused it at B12839 after 2,368,975 processed instructions. Physical and rounded frames are 480 + 0 bytes. The verdict was added to the shared index. BTF shows the byte load from RBX followed by a 32-bit RCX write; the matching native instruction is the unique `movzx ecx,BYTE PTR [rbx+rax*1]` at P0xdc9. Guest verification source and binary identity are in verify-identity.json. The predecessor B at 85e0ff8bdd retains its refusal at B12368/P0xce4 after 1,129,001 instructions, with its own 512-byte rounded chain.

post-1O5BCt: refused; action retained.

Named application counts remain Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. No other application or the remaining twelve requests was generated or loaded.

Local initialization exploration starts at P0x45b with R13 identifying the buffer map, R14 the data map and RSP the native stack. It visits 585 abstract states and reaches two states after P0x62b: base+4096 with count 4096, and base+4086 with count 4086. The latter comes from P0x595/P0x599 and P0x5bd/P0x5c3. The intervening read helpers write eight-byte stack buffers. This local evidence supplies no production State fact and is not a whole-program proof.

A transfer needs the bounded fact `position=base+zext32(count), 0<=count<=4096`. For `A=min(length,count)+int(length<count)`, count publication changes the residual `position-base-count` from 0 to A; pointer publication restores 0. An equality-only abstract-domain input (count 4097, length 0) takes the above-4095 guard after storing count 4096 and leaves position at base+4097. This input distinguishes domain facts; its source reachability is not established.

Under the bounded premise, the native count guards are untaken. CFG traversal reaches first position publications P0xa40/P0xa57/P0xa72/P0xab1 in the inline region and P0x2bb9/P0x2c02/P0x2c4d in the callback region, with no exit before a publication. Each region contains two helper calls; this CFG traversal does not prove their memory effects. Those effects, temporary residual witnesses, overlapping writes, every predecessor at joins and callback-return projection remain to be represented in the production analysis.

Exact next step: restore the six saved candidates on current master. Add the bounded cell equality plus a temporary publication witness to State; seed both initialization paths and meet their common relation; compose the two helper effects in each update region and drop facts on unaccounted overlapping writes. Export the relation through callback returns and every loop join. Use it only on the native positive-count path to emit base+4096-kept at P0xccb, retaining no-progress values and native ADD flags. Generate the two still-refused representatives and compare against this task's retained B; claim/load only different eligible B once. Generate the other twelve only after a representative is accepted; land on named acceptance gains.

Raw output: /workspaces/kprog-raw/xtetlimit187/. No external blocker was observed. The bounded relation and its split-store/callback transfer are the unfinished implementation work.

The second representative generated in 306.6 seconds and compared different against its retained predecessor. Its claim reused the indexed refusal of post-13aOPX, with zero extra loads. No jobs remain. The task worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit187-20261207T143537Z/ and removed at 14:35 UTC; compiler scratch was removed and raw outputs retained.
