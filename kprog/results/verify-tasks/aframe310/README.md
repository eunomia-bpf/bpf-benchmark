# aframe310: assembly parser registration and region lifetime evidence

The sole request is Tracee post-5VMIVk, entry trace_security_bprm_check. Its retained acceptance count remains 0/1. The aframe299 collector was run once. At source 546a7ab6b9, retained-input emission ended with return code -6 after 419.902 seconds. Its pass examined 10,578 frame objects, found 69 eligible spill slots, replaced zero reloads and removed zero slots. The first fatal diagnostic is colored-before-prologepilog.log.gz:7343215: LLVM reports that the streamer has no assembly parser for inline assembly. This is a code-generation failure, with no object frame measurement or checker verdict.

The aframe299 fresh generation ended with status error after 7,200.1 seconds: timeout 7200 s. Its source_commit and source_commit_end are 546a7ab6b99824fe334527552f64708d6f8ee612. Its complete source_identity_history remains in predecessor-gen.json. It produced no fresh B, frame measurement, byte comparison or checker verdict.

The completed predecessor worktree was saved and dropped at 14:37:34Z before its TTL. Its 26 candidate commits were restored into the aframe310 task worktree, retaining both sets of freeze rows. New candidate d567fd0f1a registers LLVM target assembly parsers in the ordinary IR-to-object driver. P, the checker, stack limits and the post-verification path keep their existing semantics. The design sentence is recorded in the production commit. Candidate patches and the restored commit mapping are durable in /workspaces/kprog-raw/aframe310/candidates/ and candidate-commits.tsv. This candidate has not landed.

Ten reaching-definition fixtures preserve 40 interpreted inputs, and LLVM's machine verifier accepts all ten. The nonconstant-spill fixture matches ordinary LLVM executable bytes and BTF. A new inline-assembly fixture contains a real BPF instruction and an empty memory barrier; candidate and ordinary LLVM executable bytes, BTF and BTF.ext match. validation.json records these checks.

A diagnostic on the retained typed input follows GEP, casts, PHI and select address uses, records read/write/ordered uses, and computes common dominator and postdominator boundaries. It describes source storage, without transforming it. It records 1,371 allocations / 10,558 bytes; 54 closed address graphs / 276 bytes; five unordered closed allocations / 40 bytes. All five have the function entry as common dominator. There are zero closed unordered single-terminal-block allocations and zero entry-initialization-plus-one-other-terminal-block allocations. The complete witnesses remain in /workspaces/kprog-raw/aframe310/storage-regions.json.

The two largest source allocations, ordinals 1348 and 1349, each occupy 248 bytes. Their allocation instruction ordinals are 1350 and 2221. Following merged addresses reaches 19,420 and 14,812 terminal blocks; both have entry as common dominator and no common postdominator. Each has one stored-address use: retained-IR instructions 372323 and 372324, in block 55974, store their addresses into the existing 128-byte helper capture at offsets 0 and 8. escape-witnesses.json records the exact allocation, destination and constant-offset evidence. The 128-byte capture is passed to the existing helper. The 80-byte allocation has ordered accesses. These observations identify the address lifetimes to resolve before extracting another region into the existing single-helper layout.

The earlier retained B keeps its recorded frames: entry 3,664 bytes, helper 664 bytes; rounded chain 3,680 + 672 = 4,352 bytes. The earlier machine-CFG witness remains instruction 1,265,253 in bb.173900..preheader44275.i.i, original log line 2,963,009, loading stack slot 1369. Its direct-only peak is 748 bytes: 692 backend-spill bytes and 56 source bytes. Its allocation peak is 2,758 bytes with 1,994 pinned bytes. Largest pinned objects include two 248-byte allocations, the 128-byte capture and an 80-byte allocation. retained-frame-witnesses.json preserves that provenance. These are predecessor measurements, not frames for the unfinished new emissions.

Candidate retained-input emission and fresh generation are running from d567fd0f1a. jobs.json records PIDs, paths, expected finish and the 17:37:34Z worktree TTL. Emission driver / compiler: 1652778 / 1652785, expected 14:47Z. Fresh generation driver / generator: 1652779 / 1652780, expected by 16:40Z (its 7,200-second limit). Generation uses only the named request, task worktree gen.py, CPUs 14-19 and the generation-only six-GiB limit. Emission uses CPUs 8-13 and six GiB. Logs and evidence are written directly to /workspaces/kprog-raw/aframe310/. No load, vindex claim, acceptance or landing is reported.

| Application | Retained accepted before | Retained accepted after |
| --- | --- | --- |
| bcc | 23/23 | 23/23 |
| cilium | 28/28 | 28/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 140/169 | 140/169 |
| arm64 total | 264/349 | 264/349 |
| named post-5VMIVk | 0/1 | 0/1 |

These are retained census counts from the task prompt, with no new census.

Exact next step: after colored-emission.rc appears, run python3 /workspaces/kprog-raw/aframe310/collect-colored.py once. It records the candidate statistics, object frames, BTF and bsame comparison against /workspaces/kprog-raw/aframe297/retained-bpf.o. Collect generated-colored/*/gen.json and generation.rc separately when generation ends, preserving its source_identity_history. Inspect a fresh successful B with inspect-object.py and compare against the latest retained B with bsame.py, deciding by its printed first word. A rounded chain above 512 bytes stays unloaded. A same B retains its indexed verdict. For a different B whose rounded chain fits, prepare the aregen request context and map shapes, claim with vindex, and load only an exit-1 reserved key once in the 16-GiB Spark guest; retained and busy claims stop the load path. Record that result with vindex add and vlog.py. Land aframe310 only on a named gain, otherwise preserve candidate evidence and drop it when its running jobs finish, before 17:37:34Z. For further frame reduction, resolve the capture-field uses at instructions 372323/372324 and the peak block into a region with explicit live boundary objects while preserving ordered accesses and the single-helper/BTF layout.

Blockers: candidate object emission and generation remain unfinished; the last measured rounded chain is 4,352 bytes. The workspace has no direct route to Spark; a fitting changed B uses the documented relay.
