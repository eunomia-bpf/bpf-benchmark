aframe127: measured arm64 copy-tail positions

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee). Named cohort before: 0 accepted / 1 refused. After: 0 accepted / 1 refused. Other applications: zero generations and loads; application totals remain with the coordinator census.

One diagnostic capture of retained B at 9ec6108c4e completed on Spark1. Its SHA256 matches a3fd983dca5cff1e342a71feb6acdeb5dbe0b3a33217c74d6de2c09a021faf3a. The capture contains 751,900 instruction records at 14,231 distinct instructions in its 1,073,741,823-byte buffer. The original indexed refusal remains: 16,777,217 processed instructions, 448-byte stack, stopping at B26400. The diagnostic is not another ordinary verdict or an additional acceptance.

B25860-B25871 each have 1,099 recorded visits and map through BTF to native P0x3318: strh w10, [x11, w9, uxtw]. At B25860, the recorded offset register has ten distinct logged states, in four-byte steps. B26398-B26400 each have 307 visits; subsequent real instructions through B26418 each have 306. B26402 and B26405 are immediate-continuation slots, with zero instruction records. The fixed SP+112 store at P0x2ed4 includes unchanged tag-word read/write pairs. B26400 has two distinct logged states; B26398 has 91. These are capture record counts, not total checker processed counts.

Recovery 9e0e3c5ad6 restored the saved chain over master and was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-aframe127-20261206T004023Z. Recovery 6ce669a512 restores it in the current task tree. Candidate a44b35e88a125b15102f9f924cc18f8e3f34c069 selects four-byte-step tail bases instead of eight-byte-step bases and retains the native ORR index update after the word tail and ADD after the halfword tail. The independent native-CFG equivalence check passes 3,168 cases, including ordered overlapping memory, full registers, upper X9 bits and NZCV. The generic fallback remains. This follows design.md's faithful ISA interpreter specialized to P. Source and verification-tool commit: a44b35e88a125b15102f9f924cc18f8e3f34c069.

Generation exit: 0. Comparison: different: sec kprobe/trusted. Claim exit: 1. Candidate verdict: pending. Land exit: none. Drop exit: none.



Raw evidence: /workspaces/kprog-raw/aframe127. Diagnostic Spark output: /home/yunwei37/kprog-verify/aframe127-diagnostic (driver 1795078, guest launcher 1795085, completed upload). Generation driver PID: 185318. Pipeline PID: 187824. Transfer server PID: 189799. Candidate Spark output: /home/yunwei37/kprog-verify/aframe127-load. Relay request: aframe127-5.sh; transfer port 19727. Expected generation and first-load completion around 2026-12-06T01:00Z; this estimate is not a completion record. Generation alone has the 6 GB virtual-memory limit; guest loads run outside it.

Exact next step: The running after-generation.py pipeline owns the next step: generation.rc, then load-next.py once. It compares with aframe125 using bsame.py, stops for same/retained/busy, and queues exactly one first load for a changed reserved B. Read load-next.rc, postprocess.done and the indexed verdict; the driver lands an acceptance or saves and drops a refusal. If the pipeline exits before those markers, inspect pipeline.log and continue from its recorded last completed action.
Blocker: the named request has no landed acceptance; follow the recorded generation and first-load state.
