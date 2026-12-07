aframe271: source partition candidate committed; corrected request generation is running. No landing or checker verdict yet.

Candidate HEAD b59cee7895 in /var/tmp/kprog-worktrees/kprog-aframe271. Restored aframe269's saved chain through 73a5051fb7. New source partition changes relative to that restore: production +185 lines, fixture +88, freeze evidence +3. Source regions precede macro expansion, borrow the entry's typed local cells and shared architectural byte storage, optimize independently, then inline before the established LLVM region pass. The fixture covers 4096 executions, local pointer arrays, shared globals, backward edges, early returns and cleanup scopes; BTF, the entry section and canonical stack-map identity remain. Temporary frontend helper functions are removed.

Preliminary expansion: all 47 regions compile; RSS 143180..542464 KiB. PC 0x5a0c (ldrh w8, [x29, #3466]), previously whole-source 77816:85, is region 29, native 0x578c..0x5a88: compilation peak 331540 KiB. First full attempt at 5c1ff64268 completed 47 region expansions and optimizations, IR linking and inlining: maximum clang 545612 KiB, opt 3111680 KiB, linker 1692128 KiB. It stopped during the established region pass after the section-preserving and helper-layout fixes were committed. Its measurements stay in full-region-measurements.jsonl and first-attempt-summary.json.

Current generation at b59cee7895: PID 850479, started near 01:26Z. Command /workspaces/kprog-raw/aframe271/generate-current.sh. Output /workspaces/kprog-raw/aframe271/generated-current/arm64_qemu_corpus_19700101_000002_713901-post-5VMIVk/; logs generation-current-driver.log and current-region-measurements.jsonl in the same raw directory. All generation processes have 6291456 KiB address-space limits. Expected whole-generator finish approximately 01:45-02:00Z; its per-request timeout is 7200 seconds. Worktree created 01:06:20Z, TTL ends 04:06:20Z; finish or save/drop before the reaper near 03:51Z. Candidate patches are durable under raw/candidates/.

No complete request B yet: no full-request frame measurement, bsame comparison, claim, load or verdict. Exact-request index scan has zero records. Other 19 manifest requests were not generated. Ten real inner-map shapes were resolved from the request's compressed application log; inner-provenance.json records its identity.

Counts before -> after (inherited census; zero new request verdicts): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169; total 264/349 -> 264/349.

Exact next step: read existing generated-current gen.json and current-region-measurements.jsonl, without regeneration. On success, run raw/prepare-load.py: it checks source identity, measures rounded direct-call chains (<=512 B), compares through bsame.py (canonical digest if no retained B exists), and claims once. Retained (0) or busy (3) stops. Reserved (1) alone permits raw/package-load.py, server.py on port 20271, and load.py 1 through a new spark-relay request for spark1. load.py requests a 16 GiB guest and real inner shapes; update its pod address from hostname -I if it changes (currently 10.42.1.20). Start the Spark job detached. Collect its result archive, add the accepted/refused verdict with vindex.py, and summarize using vlog.py. Land aframe271 only on the named gain; otherwise retain the instruction evidence and save/drop. A generation error is summarized from its first diagnostic and region RSS; no accepted B is regenerated or reloaded. Continue the other 19 requests after the representative step.

Commits (candidate, unlanded):
b59cee7895 Carry entry macro bindings into the first source region
a18b583f08 Keep the entry section on the reassembled source definition
a61a35dfbb Exercise source regions across cleanup scopes and typed section data
16001eb6e2 Retain canonical source state and remove frontend partition helpers
5c1ff64268 Partition native source before frontend macro expansion
73a5051fb7 Bound frontend expansion of stack write events
5cdd5f35ea Retain native boundary labels without frontend temporary names
eecfa5f6fb Check emitted BTF line record preservation
ccbc30ab25 Share scalar-store debug locations by source line

Receipt: kprog/results/verify-tasks/aframe271/README.md. Raw output: /workspaces/kprog-raw/aframe271/. No timing or paper work.
