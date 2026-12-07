# aframe285: full-width tag choice and capture-access specialization

Request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r. Twenty-four prerequisite candidates were restored on current master. Saved candidate 33394e2f5bb8c589038604c3cba86e0c903e6173 adds 245 production lines and deletes 12, plus 3 freeze-evidence lines and 69 fixture lines. The candidate and prerequisites are saved under /workspaces/kprog-raw/worktrees-saved/kprog-aframe285-20261207T052338Z/. The task worktree was removed. No production change landed.

| Same prerequisite chain | Entry / helper | Rounded chain |
| --- | --- | --- |
| Packed tags, aframe283 fresh output | 528 / 64 B | 608 B |
| Full-width tags, aframe285 fresh output | 512 / 24 B | 544 B |
| Selected full-width IR after the saved candidate | 512 / 24 B | 544 B |

The candidate keeps full-width tags. The full-width generation records source base af05059dff2b1b878bcf1eed6c58006999807874 with the experimental header, source content 256bb003815b0693626a7bff6ee80ae783ea010074d4cd634989a8e2cef8306f, final bitcode SHA256 3088341502d959cbefea5e39b17c793ce0acd77803c5a724537447c9b3b81954. Its input and output source identities agree. The candidate frame diagnostic applies the committed optimizer to that retained IR; it is not a fresh candidate-source generation. generation.json and final-summary.json preserve these distinctions.

The new pass distributes short joined block prefixes over distinct incoming edges, keeping the selected object and the order of every executed memory operation. It shares module metadata while remapping local SSA values. Straight access bridges are merged for a further specialization pass. The recipe then separates closed constant capture fields across the existing helper boundary before lifetime analysis. Direct cyclic pointer PHIs, ambiguous repeated edges, volatile or atomic selected accesses, calls and long prefixes retain their existing form. No runtime test or refusal is added.

On the packed retained IR, specialization changes 3863 accesses, merges 1252 straight bridges and changes another 1252 accesses; capture field separation reports zero objects. The bounded witness follows PHI 71498 (capture offset 123 versus __a64_x27_tag), PHI 71507, then store 71513 in do.body1293669.i.i.i. Its companion pointer-value path is PHI 71497, PHI 71506, store 71512. The packed diagnostic remains 528/64 B.

On the selected full-width IR, joined-access specialization changes zero operations and one closed capture is separated. The frame diagnostic remains 512/24 B: 350 resident bytes and 160 spill bytes in the entry, including the 88-byte tag arena and a 32-byte capture. The entry live-register witness is machine block 31482, cond.false2279031.i.i, slot 3666592r, MOV_ri; the nonrematerializable peak is 208 B with a 128 B diagnostic spill lower bound under an 80 B register capacity. The rounded chain exceeds 512 B by 32 B.

Validation: all 114 optimizer fixture groups, 11 joined-access fixture groups and 8 capture-field fixture groups pass. The focused semantic groups compare 65536 inputs at O0/O2 and cover loaded pointer alternatives, alias ordering, critical edges, multiple accesses, volatile/atomic operations, direct and indirect cyclic PHIs, and same-object offset bridges. Generation, frame/live diagnostics and production validation exit statuses are zero. All task jobs have completed.

Comparisons, claims, guest loads and new stock-checker verdicts: 0 each. The measured rounded chain remains above 512 B. Counts before -> after, carried from aframe284 without a census: bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; named 0/1 -> 0/1.

Exact next step: restore the saved 25-candidate chain, keep the full-width frontend and its measured helper partition, and inspect the 88-byte tag arena's typed accesses after partitioning. Implement late IR packing only where all tag lanes, upper-bit uses, whole-arena invalidation and volatile access order are proved preserved; measure the entry/helper frames while retaining that partition. The required reduction is 32 B in the rounded chain. The selected retained IR is /var/tmp/kprog-tmp/aframe285/production-final.bc. Once every rounded chain fits 512 B, regenerate the named request from the candidate source, compare with the latest retained B using bsame.py, claim its actual context, load only a different newly reserved B once, and land on its gain. The packed nested joins remain a separate recorded diagnostic, rather than the selected-width blocker.

Design sentence: kprog/docs/design.md pipeline step 2, "compile-time specialization of trusted interpreter I to P". The standard checker and loader remain unchanged. Raw logs and outputs remain under /workspaces/kprog-raw/aframe285/.
