# arm64 Tetragon copy-offset continuation

The named baseline contains 16 refused requests and 0 accepted requests.
The retained probe4 per-program loads contain 16 refused requests and 0 accepted requests.
Each phase retains its own verdict and instruction count in `verdicts.tsv`.

The saved draft preserves the native comparison across a flag-preserving MOV,
recovers the signed scalar select, and expresses the two adjacent loop-index ADDs
as their exact modulo-32 affine relation. The second candidate retains that
relation through the existing tied-register opacity primitive. The arithmetic
check covers 50,070 cases including wraparound boundaries.

Native evidence for post-3zovZd is in `copy-native-evidence.json`: the length
comparison/select is at P0xae4/P0xaf0/P0xb00, and the loop-index ADDs,
comparison, MOV and branch are at P0xb4c/P0xb50/P0xb54/P0xb58/P0xb5c.
The first continuation candidate was folded back by the compiler and remained
refused at B5095: value_size=352, offset=352, access size=1.

candidate7: post-3zovZd refused, B5095, processed=25412; invalid access to map value, value_size=352 off=352 size=1.

Production changes landed: none. Classification: unresolved compiler-range investigation.
The inherited worktree reaches its three-hour TTL at approximately 03:00 UTC;
its draft was saved and the worktree was dropped with wt.sh.
Spark SSH authentication returned Permission denied; continuation loads used
one 2-vCPU, 2-GiB TCG guest on lab CPUs 18-19.

Next: resolve the remaining range loss, generate and load all 16 named requests,
then finish the application and all-program checks before landing production code.
The verification tool commit is recorded in `artifacts.json` and
`candidate6-tool-commit.txt`. Raw products and logs remain under
`/workspaces/kprog-raw/atetcopy/`.


## atetcopy5

The 16 named Tetragon requests retain a baseline of 0 accepted / 16 refused.
The latest completed result for each request is 0 accepted / 16 refused;
`continuation5-verdicts.tsv` identifies the phase, first refusal, B index and
processed-instruction count for each request. The latest completed
post-3zovZd trial is candidate11: refused at B5098, processed 29253.

The retained candidate12 source generated all 16 requests: one in
`/workspaces/kprog-raw/atetcopy/atetcopy4/candidate12/` and fifteen in
`named-rest/`. Every generation records source commit
`0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07` plus the same two-file draft,
with matching source identities at generation start and finish. The current
retained source hashes match `candidate12-sources.sha256`.
`continuation5-status.json` records B/proof digests and source identities.

At the recorded observation, candidate12 has zero verdict files. Its TCG
guest, PID 1093362, is running with an empty console log. The remaining
fifteen loads wait in wrapper PID 1120359 for this guest to finish and
post-3zovZd to be accepted. The load wrapper records verification-tool
commit `7af777daa2130dff6b77289e410a0e3e1cdbb473`; its recorded file hashes
match the shared load-tool files at this observation. Both Spark SSH
connections return `Permission denied (publickey,password)`.

Production changes landed in this step: none. The empty atetcopy5 worktree
was dropped through wt.sh. The inherited worktree and running jobs remain
in place. The saved `publish.py` is a pending collection script.

Next: collect the existing candidate12 guest result from
`atetcopy4/candidate12-verdicts/` and `atetcopy4/guest12.log`. If it accepts,
collect the existing remaining-load wrapper results from
`atetcopy4/named-rest-verdicts/`. If the guest continues without output,
restore the authorized Spark SSH path or diagnose that existing guest.
Start source work from `atetcopy4/candidate12.patch` and
`atetcopy4/candidate12-sources.sha256`; integrate it with current master in
a task worktree and generate B there before any production landing.
The compiler-range/P-side classification remains open.


## atetcopy6

The retained candidate12 B were loaded once each in the inherited 2-vCPU,
2-GiB KVM guest on spark1. The named Tetragon cohort changed from
0 accepted / 16 refused in the baseline to 16 accepted / 0 refused for
candidate12. All 16 B/proof/native/metadata hashes match the preceding
receipt. The verdicts and checker instruction counts are in
`continuation6-verdicts.tsv`; the compressed logs are in `logs/continuation6/`.
Fourteen requests processed 9,913,749 instructions with stack depth 456+0;
post-Dm04J3 and post-vA39Fl processed 10,039,406 with stack depth 448+0.

The loads used verification-tool commit
`7af777daa2130dff6b77289e410a0e3e1cdbb473` and guest kernel `7.0.0-rc2+`.
`continuation6-artifacts.json` records the source, tool, executable and log
identities. The saved source is commit
`0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07` plus
`continuation6-candidate.patch`, with hashes in `continuation6-sources.sha256`.
Windows OpenSSH reached spark1. Archive hardlinks were materialized as
regular files before any load. The guest wrote load.status=0 and all
16 verdicts; the attach client exceeded its exit wait after the loads.
That client was removed by its exact PID and the guest remained running.
The previous lab guest and waiting wrapper were preserved.

Production changes landed in this step: none. The clean atetcopy6 task
worktree was dropped through wt.sh. Application-wide and all-program
master totals remain the coordinator census's responsibility.

Next: integrate the saved candidate12 patch into a fresh task worktree at
current master, generate these 16 requests from that worktree, load the
new B, then commit and land after the named cohort gains with nothing
accepted lost. The prior generation was at the older source identity
above; its acceptance is retained as this run's result.

## atetcopy7

Candidate12 was integrated on base 434e98cfab and committed as
2eb5a30e25 (two production files, 103 added / 9 removed lines).
The integration preserves the current CS comparison support. The retained
CSEL control-flow and clobber checks passed against this source, including
300,048 signed-selection equivalence cases.

Seven named requests generated B before this step ended. The initial
generation attempts record missing sparse-checkout includes; kinsn module
headers, libnativeloader and formal headers were added to the task checkout.
Every completed generation record remains in continuation7-generation-records.json.

Fresh post-namdQ3 was loaded once in a new 2-vCPU, 2-GiB KVM guest using
the existing Spark kernel and root image. Its checker result is refused:
number of funcs in func_info doesn't match number of subprogs.
It processed 0 instructions with stack depth 0 and has no refusing B index.
The fresh B has executable sections of 42 and 8,466 instructions, with one
func_info record per section and zero raw pseudo-call instructions.
The retained accepted B has 30 and 8,114 instructions in its executable
sections. continuation7-object-comparison.json records their static structure.

The named baseline remains 0 accepted / 16 refused. This fresh run contains
0 accepted / 1 refused / 15 not loaded. The preceding retained candidate12
run keeps its independent 16 accepted / 0 refused result.
The load used verification-tool commit
7af777daa2130dff6b77289e410a0e3e1cdbb473.
Per-request states are in continuation7-verdicts.tsv and the checker log
is in logs/continuation7/post-namdQ3.log.gz.

The inherited guest's container reports StdinOnce=true and the attach
attempt received no guest response or verdict. A guest for this task
provided the fresh load above; the inherited guest was preserved.
The task's two generation groups were stopped by their recorded process
group ids at this step boundary. The committed worktree was saved and
dropped through wt.sh. Production changes landed in this step: none.

Next: resolve the fresh func_info/subprog-count mismatch for post-namdQ3,
starting from the object comparison, retained fresh B, verifier log and
saved integration commit. After that change, generate and load the sixteen
named requests from the integrated source and land on the cohort result.


## atetcopy8

The saved copy-offset candidate was applied cleanly to base ffdef03efa and
committed as d1f5760e87 (two production files, 103 added / 9 removed lines).
Seven named requests generated fresh B from this committed source; source
identities matched at the end of generation. Python syntax and diff checks passed.

Fresh post-3zovZd and post-Bf5yku each refuse at B5794:
`R1 bitwise operator ^= on pointer prohibited`. Each processed 18,004
instructions with stack depth 464. These loads reached instruction analysis.
The named Tetragon baseline is 0 accepted / 16 refused; this run records
0 accepted / 2 refused / 14 not loaded. The retained candidate12 result
remains 16 accepted / 0 refused in its separate run.

B5787 bounds the scalar offset to 0..16383; B5788-B5789 add it to a map-value
pointer with fixed offset 144. B5793 copies that typed pointer to R1;
B5794 complements it and B5795 shifts right by 63. The generated source
window records P0xb10 `adds`, P0xb18 `b.pl`, and P0xb1c `tbz` of bit 63.
The retained native proof object contains these same native instructions.
The complement-and-shift implements a pointer sign test in B, and the
stock checker refuses pointer XOR. The faithful representation of that
native sign test is unresolved; no P-side classification is assigned here.

The load used verification-tool commit
7af777daa2130dff6b77289e410a0e3e1cdbb473 and kernel 7.0.0-rc2+.
Per-request states, object digests, checker logs and instruction windows
are retained in the continuation8 files. Raw output is
/workspaces/kprog-raw/atetcopy/continuation8/.

The task generation process group 1206283 was stopped at this diagnosis.
The task guest received its finish marker for orderly shutdown. The task
worktree was saved by wt.sh at
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy8-20261203T043335Z.
Production changes landed in this step: none.

Next: start a fresh task worktree and apply continuation8-production.patch.
Use continuation8-refusal-window.txt, continuation8-B5794-source-window.txt,
and continuation8-native-P-window.txt to trace pointer sign materialization
through the ADDS NZCV and PL/TBZ lowering. Preserve the native branch semantics
and pointer type in B. Generate the changed post-3zovZd once, then cover the
sixteen named requests after that cause is resolved. The coordinator census
provides application-wide and all-program counts after a landing.


## atetcopy9

Candidate 847a6f39a198c612fa80af051938255a436d8466 integrates the preceding
comparison-range patch and expresses the generic dispatcher's 64-bit ADDS
N flag with a signed comparison in B. Two production files changed,
117 lines added and 9 removed. Python syntax, diff and source-identity
checks passed. The candidate remains saved and unlanded.

Fresh post-3zovZd generated and was loaded once. It refuses at B4660:
`R1 bitwise operator ^= on pointer prohibited`; 19,029 instructions
processed, stack depth 344. This run records 0 accepted / 1 refused /
15 not loaded against the named Tetragon baseline of 0 accepted / 16 refused.
The other named requests retain their earlier records. The separate
candidate12 result remains 16 accepted / 0 refused in its retained run.

At B4655 the scalar offset is 0..16383. B4656-B4657 form the map-value
pointer with fixed offset 144 and that bounded offset. B4659 copies it;
B4660 complements it and B4661 shifts it by 63. B4664-B4665 use the
result for P0xb18's PL branch, and B4666 is the following sign branch.
The native proof object retains P0xb10 ADDS, P0xb18 PL, and P0xb1c TBZ.

The generated known-op path dispatches ADDS_IMM through
ARM64_SIM_DIRECT_BODY_12 in kprog/arm64/arm64_sim_direct.h, which calls
KPROG_ARM64_EXEC_ARITH_WRITEBACK and writes the register without the
candidate's N materialization. The candidate changed the separate
ARM64_SIM_L_EXEC dispatcher in arm64_sim_local_bpf.h. The active direct
handler therefore retains the original sign lowering at this site.
This is an unresolved B-side representation issue; no P-side classification
is assigned.

The load used kprog/verify commit
7af777daa2130dff6b77289e410a0e3e1cdbb473 and kernel 7.0.0-rc2+.
The task's generation completed and its Spark guest powered down.
The inherited guest remains running. Raw artifacts, verifier logs,
guest log, digests and source evidence are in
/workspaces/kprog-raw/atetcopy/continuation9/.
wt.sh saved the worktree at
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy9-20261203T044326Z
and removed it. No production change landed.

Next: create a fresh task worktree and start from continuation9-production.patch,
continuation9-direct-adds-window.txt, continuation9-refusal-window.txt and
continuation9-B4660-source-window.txt. Carry the exact ADDS N predicate into
the known-op direct handler, preserving all NZCV semantics; the candidate's
local macro is in arm64_sim_local_bpf.h, and the active handler is
ARM64_SIM_DIRECT_BODY_12 in arm64_sim_direct.h. Generate changed post-3zovZd
and load its fresh B once. The sign lowering remains untested on that
active path. After resolving it, cover the sixteen named requests and land
only on gain without any accepted program lost among them. Application-wide
counts come from the coordinator census.


## atetcopy10

Candidate 86ed612898 applies the preceding comparison-range patch while
preserving master's expanded comparison conditions and applies the exact
64-bit ADDS N predicate in the active ARM64_SIM_DIRECT_BODY_12 handler.
The three production files have 126 added and 20 removed lines; the
freeze record adds one line. Generation and source identity checks passed.
The candidate is saved and unlanded.

Fresh post-3zovZd generated and was loaded once with kprog/verify commit
7af777daa2130dff6b77289e410a0e3e1cdbb473 and kernel 7.0.0-rc2+.
The checker refuses with `BPF program is too large. Processed 16777217 insn`.
The last logged instruction is B6212, a jump; this is an analysis-budget
refusal rather than a refusal of that individual instruction.
The limit is 16,777,216, stack depth 344, max_states_per_insn 64,
total_states 767255 and peak_states 1514. Verification time is 21648224 usec.

The retained run contains 0 accepted / 1 refused / 15 not loaded against
the named Tetragon baseline of 0 accepted / 16 refused. Each earlier run
retains its own result. No P-side classification is assigned. Immediately
before termination, B6210 reloads 102, B6211 adds it to a scalar bounded
32..39 and obtains 134..141, and B6212 jumps forward 770 slots. B6035
retains a map-value pointer at fixed offset 144 with variable offset
0..16383; B6146-B6148 store at fixed map-value offset 162. The ending
register and branch state is retained in continuation10-refusal-window.txt.

The task's generation and Spark KVM guest completed. wt.sh saved the
candidate at /workspaces/kprog-raw/worktrees-saved/kprog-atetcopy10-20261203T045338Z
and removed the worktree. Raw artifacts remain at
/workspaces/kprog-raw/atetcopy/continuation10/. No production change landed.

Next: apply continuation10-production.patch in a fresh task worktree.
Start from continuation10-refusal-window.txt, continuation10-B6212-window.txt,
continuation10-sign-predicates.txt and continuation10-direct-adds-window.txt.
Trace the native copy loop and its existing branch predicates to locate
which loop or flag states keep the checker from merging equivalent states;
carry the existing native bounds and relationships into B while preserving
NZCV and branch semantics. Generate changed post-3zovZd and load that fresh
B once. After resolving this refusal, cover the sixteen named requests.
Application and full-corpus totals come from the coordinator census.


## atetcopy11

Static comparison of retained post-3zovZd B identifies scalar probe-read
inlining in 7781c68d58 as a concrete structural difference to test next.
The accepted B contains a 30-slot scalar-read subprogram and 23 call sites;
continuation10 has no subprogram calls. Main B grows 8114 to 8436 slots,
with 706 to 777 conditional tests and 0 to 8 gotol instructions. The native
proof SHA-256 is unchanged. The reconstructed source does not match the
byte-copy outlining pattern; the single MIR exit inversion maps to native
P0xd28 RET dispatch. See continuation11-diagnosis.md and continuation11-comparison.json.

This session records no new load. Named Tetragon baseline remains
0 accepted / 16 refused; the retained candidate12 run remains
16 accepted / 0 refused. Retained continuation10 remains
0 accepted / 1 refused / 15 not loaded. Application-wide totals are provided
by the coordinator census. No production change landed and no P-side
classification is assigned. The worktree was saved and removed.

Next: preserve constant-width scalar-read specialization across a B
subprogram boundary, starting with continuation10-production.patch and
continuation11-diagnosis.md; generate changed post-3zovZd and load it once.
After acceptance, cover the other fifteen requests.


## atetcopy12

Candidate 2482b89d5e applies continuation10-production.patch and changes the
scalar-read routine from static always-inline to static noinline. The three
production files have 127 added and 21 removed lines; the freeze record adds
one line. Generation and source identity checks passed. The worktree was
saved and removed; the candidate remains unlanded.

Fresh post-3zovZd B was generated and loaded once with kprog/verify commit
7af777daa2130dff6b77289e410a0e3e1cdbb473 and kernel 7.0.0-rc2+.
The checker refuses at its analysis limit: 16,777,217 processed instructions,
last logged B5704, stack 344+0, max_states_per_insn 69, total_states 617256,
peak_states 1395. B5704 adds an offset to a map-value pointer; the log reports
the analysis limit rather than an individual memory-access refusal.

B has 23 scalar-read subprogram calls, a 30-slot subprogram, 8393 main slots,
777 conditional branches and 8 gotol instructions. The native proof object's
SHA-256 remains 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
Restoring the call boundary alone did not resolve this fresh refusal.
In the final loop window R0 is 40; R1 advances 11, 12, 13; B5708 compares
R1 < R0, and the following tag test takes the edge to B5703. The base pointer
retains fixed offset 24 and variable offset 0..122. The compressed full log
and final 45 lines preserve the register and branch evidence.

Named Tetragon baseline remains 0 accepted / 16 refused. This run records
0 accepted / 1 refused / 15 not loaded. The separate retained candidate12
run keeps its 16 accepted / 0 refused result. Application-wide totals come
from the coordinator census. No P-side classification is assigned.

Next: compare this fresh B's B5703-B5712 loop control and the additional
conditional branches against retained accepted candidate12, following the
native predicates and RET-dispatch layout. Start from continuation12-production.patch,
continuation12-refusal-window.txt, continuation12-B-structural-comparison.json,
continuation11-diagnosis.md, and raw continuation11/layout-debug-chain.txt.
Generate changed post-3zovZd and load its fresh B once; after acceptance,
cover the other fifteen. Raw artifacts: /workspaces/kprog-raw/atetcopy/continuation12/.
The own Spark guest powered down. No task generation or load process remains.


## atetcopy13

This step reconstructs the arm64 generator at 47ed5dbfbd plus the current
copy-offset candidate, then advances the reconstruction by e2acbd78ac.
The task worktree starts at d3fa38a701; the committed diagnostic patches and
source hashes identify the reconstructed source separately from that HEAD.
Both attempts use kprog/verify 7af777daa2130dff6b77289e410a0e3e1cdbb473
and a separate 2-vCPU, 2-GiB Spark1 KVM guest with kernel 7.0.0-rc2+.

The first fresh B records a load error before checker instruction analysis:
`source proof subprogram section holds several functions`. The second fresh
B includes e2acbd78ac's static byte-copy linkage and reaches the checker.
It is refused at the analysis limit: 16,777,217 processed instructions,
last logged B5616, stack 472+0, max_states_per_insn 82, total_states 734591,
peak_states 1104. B5613-B5615 obtain a nonnull map-value pointer and add
fixed offset 24312; the next logged instruction is B5616. The refusal is
the analysis limit, not a memory-access diagnostic. The final 38 log lines
retain the register and branch evidence. Both P proof hashes remain
036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.

The retained accepted candidate12 generation records source commit
0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07 plus its two-file patch.
47ed5dbfbd is its later receipt commit. Thus the task's stated accepted
source base needs this distinction. The analysis-limit refusal already
occurs at e2acbd78ac, before loop-layout commit 79355074fb and the later
long-branch and comparison commits. The first introducing change remains
unidentified. Between the actual accepted source and 47ed5dbfbd, arm64 has
three commits: e578d1ec88, 7781c68d58 and ab681a116d.

Named Tetragon baseline: 0 accepted / 16 refused. This step: 0 accepted /
1 refused / 15 not loaded, plus the separate pre-checker load-error attempt
for post-3zovZd. The retained candidate12 result remains 16 accepted /
0 refused in its own run. Application-wide totals come from the census.
No P-side classification is assigned. No production change is landed.
Both own guests powered down; inherited guests remain untouched.

Next: bisect the actual 0a27d3ffa0..47ed5dbfbd interval, beginning with
e578d1ec88 and the original candidate12 integration. Start from the retained
atetcopy4/candidate12.patch, continuation6-artifacts.json and the new
continuation13-artifacts.json. Keep candidate transformations explicit
across comparisons; continuation13-candidate-relative-e2.patch and the
base47/e2 worktree patches reproduce this step. Preserve the scalar-read
subprogram boundary and the native ADDS sign predicate when needed at the
newer points. Generate changed post-3zovZd B once per source point and load
once, then cover the other fifteen after the representative accepts.
Raw output: /workspaces/kprog-raw/atetcopy/continuation13/.


## atetcopy14

Reconstruct e578d1ec88a1d29ffc04320c0d70ad09220b4ab8 plus the original
candidate12 patch in task worktree HEAD e32478ccfc636407a288294ed0fb049185f32852.
The reconstructed files are arm64_sim_local_bpf.h, generate_micro_sim_proofs.py
and trusted_specializer.py. The last retains the pre-loop-layout compilation.
The overlapping branch cases compose candidate12's EFFECT with e578d1ec88's
CS predicate; the adjacent comparison list retains candidate12's LT case.
The committed preparation script and candidate-relative-e578 patch record
that composition, separately from the complete worktree-relative patch.

Fresh post-3zovZd B is accepted: 9,913,749 processed instructions,
stack 456+0, max_states_per_insn 70, total_states 510353, peak_states 2576.
The stock-verifier log has no refusing instruction. Verification uses
kprog/verify 7af777daa2130dff6b77289e410a0e3e1cdbb473 and a separate
2-vCPU, 2-GiB Spark1 KVM guest, kernel 7.0.0-rc2+. The guest powers down
when the one load finishes. Source hash checks pass. The P proof SHA-256
remains 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
The new B SHA-256 is 1ac0c327e94d47df363a81621cfea0bbc584ce4bcef45efa3d0f560d8ba8eff9.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | 0 accepted / 16 refused | 1 accepted / 0 refused / 15 not loaded |
| Tetragon, post-3zovZd | refused in baseline; candidate12 accepted in its retained run | accepted on e578d1ec88 plus candidate12 |

These are diagnostic cohort counts; application-wide counts remain the
coordinator census's responsibility. Production changes landed: none.
No P-side classification is assigned. The diagnostic worktree is saved
under /workspaces/kprog-raw/worktrees-saved/kprog-atetcopy14-20261203T053539Z
and removed. Raw output: /workspaces/kprog-raw/atetcopy/continuation14/.

Next: advance the historical reconstruction to 7781c68d58 with candidate12
integrated, generate post-3zovZd once and load the new B once. Start from
continuation14-prepare.py and continuation14-candidate-relative-e578.patch,
the retained atetcopy4/candidate12.patch, and the 7781c68d58 diff. Its scalar
and copy changes overlap candidate12; record the integration explicitly.
If that point accepts, advance to ab681a116d; if it refuses, the interval is
e578d1ec88..7781c68d58 for this request. After integrating the fix forward
onto current master, generate and load the full sixteen-program cohort
before landing. The earlier analysis-limit refusal at e2acbd78ac remains
recorded in continuation13. No external blocker remains.


## atetcopy15

Reconstruct 7781c68d5869b526b48467520eb0ab2d18a4bc53 plus the original
candidate12 composition retained in continuation14-candidate-relative-e578.patch.
Task worktree HEAD is 06db981e15; the full source hashes and worktree patch
identify this reconstruction separately. The header and trusted_specializer
come from the historical source point. The candidate's CMP/MOV/branch
insertion is placed immediately before the adjacent CMP/branch lowering,
after the new mask, unsigned CSEL and byte-copy lowerings. The preparation
script checks the single expected rejected hunk and records the composition.

One fresh post-3zovZd B is generated and loaded once. The stock checker
refuses before instruction analysis: `number of funcs in func_info doesn't
match number of subprogs`. Processed instructions: 0; stack: 0; refusing
B index: none. The B ELF has two GLOBAL function symbols; the P proof ELF
has three. The log is eight lines and carries the complete diagnostic.
7781c68d58 introduces the external noinline byte-copy function. The later
e2acbd78ac changes its linkage to static and records this same function-info
mismatch. This run establishes the metadata refusal at 7781c68d58; it does
not locate the later analysis-limit transition. No P-side classification
is assigned.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | 0 accepted / 16 refused | 0 accepted / 1 refused / 15 not loaded |
| Tetragon, post-3zovZd | accepted at e578d1ec88 plus candidate12 in continuation14 | refused before instruction analysis at 7781c68d58 plus candidate12 |

These counts describe the diagnostic cohort. The master application census
and the original candidate12 sixteen-program acceptance remain separate
runs. Production changes landed: none. Verification uses kprog/verify
7af777daa2130dff6b77289e410a0e3e1cdbb473 and a separate 2-vCPU, 2-GiB
Spark1 KVM guest with kernel 7.0.0-rc2+. The guest powers down after its one
load; no task guest remains. Generation source hash checks pass. P proof
SHA-256 remains 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
B SHA-256 is d055003580b36e00bd53f5d048c80b14f859e5dba244bf6d2db929e64f883ece.
The diagnostic worktree is saved at
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy15-20261203T054424Z
and removed. Raw output: /workspaces/kprog-raw/atetcopy/continuation15/.

Next: reconstruct this exact 7781c68d58 plus candidate12 source and apply
only e2acbd78ac's one-line static-linkage correction. Start from
continuation15-prepare.py, continuation15-candidate-relative-7781.patch,
continuation15-artifacts.json and `git show e2acbd78ac`. Generate changed
post-3zovZd B once, then load it once. This isolates the metadata defect
without importing intervening generator changes. If it accepts, advance
to ab681a116d with the same linkage correction; if the analysis limit is
reached, isolate 7781c68d58's scalar, probe-read, backedge and byte-copy
changes against the accepted e578d1ec88 composition. Fix forward on master,
then generate and load all sixteen before landing. This session ends at
the requested one-candidate diagnostic boundary. No external blocker.


## atetcopy16

Reconstruct 7781c68d5869b526b48467520eb0ab2d18a4bc53 plus candidate12
from continuation15-candidate-relative-7781.patch. Apply only the one-line
static-linkage correction from e2acbd78acb8d05738a83339ca1ffb90d021a663.
The header, generator and trusted_specializer originate at 7781c68d58;
the task worktree starts at 54ca400e357875d022a7a5cfdf772ab063464de7.
Preparation, patches and source hashes identify this historical combination.

One fresh post-3zovZd B is generated and loaded once. The checker reaches
instruction analysis and refuses B3996: `R1 bitwise operator ^= on pointer
prohibited`. It processes 15,896 instructions; stack depth 480;
max_states_per_insn 4, total_states 334, peak_states 311.
B3990 loads a map-value pointer with fixed offset 144. B3989 bounds the
scalar offset to 0..16383 and B3991 adds it to that pointer. B3995 copies
the resulting pointer to R1. B3996 performs XOR -1 on R1; B3997 shifts
right 63. The retained final 48 log lines carry the register states and
branches B3950, B3962, B3979..B3981 preceding this refusal. This establishes
an earlier pointer-operation refusal in the historical combination; it
does not locate the later analysis-limit transition. No P-side classification
is assigned.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | 0 accepted / 16 refused | 0 accepted / 1 refused / 15 not loaded |
| Tetragon, post-3zovZd | continuation15: function metadata refusal, processed 0 | B3996 pointer XOR refusal, processed 15896 |

These are diagnostic cohort counts. The master application census and
candidate12's earlier sixteen-program acceptance remain separate runs.
Production changes landed: none. Verification tool commit is
7af777daa2130dff6b77289e410a0e3e1cdbb473. A separate 2-vCPU, 2-GiB
Spark1 KVM guest runs kernel 7.0.0-rc2+ and powers down after the load.
Generation source hash checks pass. The B ELF has one GLOBAL function;
the P proof has three. The P proof SHA-256 remains
036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
B SHA-256 is 948e1a801db3beea7b083d7bc5f30f021ba3708309fd8c1d168e639a0ed37bf1.
Raw output is /workspaces/kprog-raw/atetcopy/continuation16/.
The worktree is saved under
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy16-20261203T055445Z
and removed.

Next: reconstruct continuation16-prepare.py's composition and apply only
ab681a116d0a02c130dc879ac9ff8f01130bf464's production line in
arm64_sim_local_bpf.h: retain ADDRESS_OPACITY immediately after reading
the map-value pointer in READ_FAULT_INTO. This advances the historical
source to ab681a116d with candidate12 and static linkage. Generate changed
post-3zovZd B and load it once. Start from continuation16-prepare.py,
continuation16-candidate-relative-7781.patch, continuation16-artifacts.json,
continuation16-refusal-context.txt and `git show ab681a116d`.
If it reaches the analysis limit, isolate 7781c68d58's scalar, probe-read,
backedge and byte-copy changes against accepted e578d1ec88 plus candidate12,
keeping the linkage and pointer-type corrections in the composition.
Fix forward on master and generate/load all sixteen before landing.
This session ends at the requested one-candidate diagnostic boundary.
No external blocker remains.


## atetcopy18

The inherited atetcopy17 worktree contains continuation16's historical
7781c68d58 composition plus candidate12, the static-linkage correction,
and ab681a116d's map-value pointer identity line in READ_FAULT_INTO.
The retained patches identify the full combination against 7781c68d58
and the inherited worktree HEAD, 5f88d3ad117d2edd2b3a98173003dded6004c95c.

One newly generated post-3zovZd B is loaded once. The stock checker refuses
B5794: `R1 bitwise operator ^= on pointer prohibited`; processed 18,004
instructions, stack depth 464. B5787 bounds a scalar to 0..16383.
B5788 obtains the map-value pointer with fixed offset 144; B5789 adds
that scalar. B5793 copies the pointer into R1; B5794 XORs it with -1,
then B5795 shifts right 63. The disassembly associates B5790..B5798 with
generated C line 2346 and shows branches B5800 and B5801 after the sign
extraction. The final 52 verifier-log lines retain the preceding branches
and register states. The pointer identity line leaves this refusal in
the generated B. Classification remains an unresolved compiler/type
investigation; this step assigns no P-side classification.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | baseline: 0 accepted / 16 refused | 0 accepted / 1 refused / 15 not loaded |
| Tetragon, post-3zovZd | continuation16: refused B3996, processed 15896 | refused B5794, processed 18004 |

Each run retains its own result. Master application and all-program totals
remain the coordinator census's responsibility. Production changes landed:
0 lines. Verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
A separate 2-vCPU, 2-GiB Spark1 KVM guest runs kernel 7.0.0-rc2+ and powers
down after the load. All five recorded source-hash checks pass. The copied
host status-polling path was corrected by materializing the completed
status at its expected host path; the guest performed one program load.

P proof SHA-256: 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
B SHA-256: 56850fbb1f5259c4cca89b5eba6dc3bc1e0f4bb1bc54a2e944a436b8907026d9.
Raw output: /workspaces/kprog-raw/atetcopy17/.
The worktree draft is saved at
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy17-20261203T062257Z;
the worktree is removed through wt.sh.

Next: reconstruct the three historical generator files from 7781c68d58
and apply continuation18-candidate-relative-7781.patch in a fresh task
worktree. Trace generated C line 2346 and B5794's sign extraction to the
native instruction and its interpreter macro before making another
candidate. Start from continuation18-{candidate-relative-7781.patch,
artifacts.json,refusal-context.txt,refusal-disassembly.txt} and
continuation16-prepare.py. Preserve native semantics and the stock checker's
pointer rules. If the operation is required by P and cannot be represented
under those rules, record the native instruction evidence and retain the
refusal. Otherwise carry the original type through that translation and
load only newly generated B. Cover all sixteen named requests before
landing production changes. This session ends at one completed candidate
and load. No external blocker remains.


## atetcopy19

Candidate12 was integrated with master 2c9d2c9dc3, preserving current comparison and copy handling. Fresh post-3zovZd generated once and loaded once in a separate Spark1 KVM guest. It refuses at B4142: R1 bitwise operator ^= on pointer prohibited, processed 17,209 instructions, stack 392. B4135 retains offset 0..16383. P0xb10 ADDS sets N; P0xb18 PL consumes !N; the interpreter add-flags and condition macros produce the sign calculation on the typed pointer. The continuation19 files retain native, interpreter, generated-source and refusing-state windows. No P-side classification is assigned.

The named Tetragon baseline is 0 accepted / 16 refused. This step is 0 accepted / 1 refused / 15 not loaded. Verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9. All four generation source hashes pass. P proof SHA-256 remains 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06. The task guest powered down after load.status=0. Production changes landed: 0; test lines added: 0. The candidate was saved and the task worktree dropped through wt.sh. Raw output: /workspaces/kprog-raw/atetcopy19/.

Next: use continuation19-candidate.patch, continuation19-generated-source-context.txt, continuation19-interpreter-context.txt, continuation19-native-context.txt and continuation19-refusal-disassembly.txt to preserve the native pointer sign/N/PL semantics within stock pointer rules. Generate a new B after that change; if post-3zovZd accepts, generate/load the other fifteen once each and land on cohort gain. Application/all-program master totals remain the coordinator census's responsibility.


## atetcopy21

The inherited atetcopy20 draft was audited at base 91594c824c2cf5005447f0d231e774d7395ae17d. Retained post-3zovZd remains refused at B4142: pointer XOR, processed 17,209 instructions, stack 392. Its offset remains 0..16383. The request metadata supplies map shapes but no numeric allocation-address envelope; the inspected flag path has no target pointer-sign fact. The source audit records this distinction, the separate native PL and TBZ uses, and two exact arithmetic examples showing why an offset bound alone cannot determine the sign. B4146 is a subsequent signed pointer comparison in retained disassembly; the checker stopped earlier, so no verdict is assigned to that instruction.

Named Tetragon baseline: 0 accepted / 16 refused. This step: 0 new generations and 0 new loads. Retained candidate19 evidence: 0 accepted / 1 refused / 15 not loaded, verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9. Proof/native/metadata identities match continuation19. Generator syntax and inherited diff whitespace checks pass. Production changes landed: 0; test lines added: 0. The inherited patch was saved and atetcopy20 dropped through wt.sh; continuation21-worktree-drop.txt records the save path.

Next: derive the target arm64 map-allocation address domain and simulator binding before choosing a faithful ADDS/PL/TBZ lowering that preserves pointer type. Start from continuation21-candidate.patch, continuation21-source-audit.json and continuation21-diagnosis.md, alongside the continuation19 native/source/refusal windows. Then generate/load a fresh post-3zovZd after a semantic change and continue the other fifteen on acceptance. Classification remains unresolved pointer-sign translation.


## atetcopy22

The target allocation domain was derived from the current arm64 kernel sources and build configuration. Spark1 Image matches the Workspace build by SHA-256. The relevant map is a per-CPU array: lookup uses this_cpu_ptr and its allocations occupy embedded linear or dynamic vmalloc areas. The conservative base envelope is [0xffff000000000000, 0xffffffffbfffffff]. The native masked offset plus 144 produces [0xffff000000000090, 0xffffffffc000408e], with ADDS N/Z/C/V=1/0/0/0, PL false and TBZ bit 63 false. The continuation22 domain and source-context files retain the derivation and identities. These facts apply to the allocated base plus the stated offset; existing MAP_VALUE tags alone do not retain that provenance interval after arbitrary arithmetic.

Tetragon named before/after: 0 accepted / 16 refused. New generations 0; new loads 0. Retained post-3zovZd refuses B4142, pointer XOR, processed 17,209, stack 392, verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9. Production changes landed 0; tests added 0. The inherited draft passed syntax and diff checks, was saved, and the task worktree was dropped. No P-side safety classification is assigned.

Next: bind the derived target envelope to nonnull map-lookup provenance and propagate the bounded interval through the native transfers and ADD; preserve typed ADDS writeback and fold flag/bit tests only when that interval proves them. Start from continuation21-candidate.patch, continuation22-diagnosis.md and continuation22-domain.json, then the continuation19 native/source/refusal windows. Generate/load post-3zovZd after a semantic change; continue the other fifteen on acceptance and land only cohort gain without a loss. Application totals remain the coordinator census.

## atetcopy24

The retained post-3zovZd proof has one x19 definition reaching the copy pointer addition: P0x198 after the nonnull lookup. The lookup, null branch, assignment and P0xb08 mask dominate P0xb0c. The CFG audit follows 802 reachable instructions with AAPCS64 call preservation and includes the later error blocks. All sixteen metadata identities match their retained baseline; their relevant map shapes are identical, with two proof-object variants across the cohort.

The renderer currently receives map symbol/value-offset bindings without map_type, and the generic MAP_VALUE tag also describes other pointer-returning helpers. The per-CPU allocation interval remains to be bound to the identified lookup origin and propagated through bounded arithmetic. See continuation24-diagnosis.md and continuation24-path-audit.json.

Named Tetragon retained counts: 0 accepted / 16 refused before and after. New generations 0; new loads 0; production changes landed 0. The retained post-3zovZd refusal remains B4142, pointer XOR, processed 17,209, verification-tool c6db3ef927932077af2c9cbe7b9507c483d222f9. Per-request counts are in continuation24-counts.tsv. Other application counts remain census-owned.

The inherited atetcopy23 draft was saved and its worktree dropped. Next: implement lookup-origin interval propagation in a fresh task worktree using continuation24-candidate.patch, continuation22-domain.json and the path audit; generate/load fresh B, first post-3zovZd and then the remaining fifteen on acceptance.


## atetcopy25

The lookup-origin interval implementation carries the per-CPU array map shape, nonnull lookup identity, register transfers and bounded in-object ADD offsets as native CFG must facts. The typed ADDS retains the pointer and derives N/Z/C/V=1/0/0/0 from the allocated kernel object and its contained offset. Its bit63 branch uses the same interval. The native comparison/MOV, signed CSEL and exact W OR lowering retain the copy lengths and offsets.

Named Tetragon before: 0 accepted / 16 refused. Fresh per-program stock-verifier loads: 16 accepted / 0 refused / 0 errors. Each of the sixteen requests was loaded once. continuation25-counts.tsv and continuation25-verdicts retain each result and processed count. Verification-tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. Other applications remain census-owned.

The interval boundary checks cover nonnull lookup, AAPCS64 preservation, the last contained object byte, the first offset outside the object, register overwrite, duplicate null-test edges and map class. The accepted probe source is identical after the duplicate-edge safeguard. Native P, kernel, loader checker and timing inputs retain their existing versions. Raw generation and load artifacts are in /workspaces/kprog-raw/atetcopy25/.

Next: run the coordinator census at the landed master commit to update application and all-program totals and assign any remaining refusal independently.
Production commit: 9feee66f5c859ba547f2b6f204ba9c1bf91e42c4. The remaining fifteen generations and loads were completed in continuation26.
