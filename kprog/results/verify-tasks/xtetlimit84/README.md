xtetlimit84: affine representation of the full loop cursor

Candidate production commits, unlanded:
- f4574e23cce7f3875f792e8ba0993d5dd27901d4: Factor bounded cursor advances without narrowing native comparisons (1539 insertions, 39 deletions, nine paths).
- b1449f073e: Account for direct native call entries in affine loop proof (6 insertions, 2 deletions).

The task worktree /var/tmp/kprog-worktrees/kprog-xtetlimit84 restores saved
candidates 84820b5159, 97048f0ab9, acb5976198, 1a5b59df06, 35345fb575,
5fc9d038a1. The restored code and new lowering are committed; neither has landed.
Freeze permission rows name the retained instruction and new proof evidence.

The completed xtetlimit83 diagnostic supplies the measured cause. No further
diagnostic was loaded. P0x21f1 sets r15d=r10d+12. P0x2235 compares full r15d
with 1000. P0x231a compares full r10d+24 with 1000. P0x2381 adds
4*(count&7) to r15d; P0x2387 publishes that full value as the next cursor.
P0x2393 copies the full cursor on normal exit. Original comparisons, native
memory operations, and native address masks remain in their original order.

The new representation saves the entry cursor and carries a cumulative advance.
At each header and normal exit it reconstructs (entry+advance) modulo 2^32.
Source tags prove a scalar entry value. A closed-CFG check requires initialization
dominance, accounts for direct call entry, and checks every header-to-header
path: one decrement of the ten-step counter, with zero or one advance.
Each advance is 12+4*(count&7), at most40. The total is at most400, so the
emitted advance mask511 is identity. This bound does not narrow the entry
cursor. Full-width comparison decisions, 32-bit wraparound, and original
masked addresses are preserved. Side exits keep the native register state.
No runtime check or refusal is added. Design conformance follows design.md's
statement that the simulator is the semantic specification and B specializes P;
post-verification transformation remains LTO.

The recognizer matched142 proof states on the retained native proof object.
The arithmetic checks cover5280 active recurrence steps, including wraparound
and comparison boundaries. Five changed-loop cases were rejected in the first
check; after the direct-call guard, a sixth rejects a call entering the header.
The separate logs preserve both check outputs. The abstract recurrence has396
(active-count,advance) states after ten iterations, all bounded by400.
These are unit/structural checks, not a new stock-checker verdict. The JSON
proof, checks, native-loop effects and exact scripts accompany this receipt.

Background pipeline PID751750 generates post-13aOPX and post-1O5BCt, compares
each B with retained xtetlimit81 using bsame.py, checks rounded combined frames
<=512, and obeys vindex claim:0 retained,1 reserved,3 busy. Only changed unindexed
B is loaded once and indexed. Generation alone has a6GiB limit; guests run
outside it. Raw output is /workspaces/kprog-raw/xtetlimit84. No other request
is generated or loaded by this pipeline. All run logs remain on the PVC.
Generation started at f4574e23cc; the direct-call predecessor guard committed
as b1449f073e during generation. Each gen.json retains source identity at both
ends. That guard leaves the matched emission unchanged; its separate recognition
check returns the same fact. No generation or load is repeated to confirm it.

Retained landed counts: Tetragon accepted0/14 ->0/14; refused14/14 ->14/14.
Representatives retain2/2 refusals; new verdicts are pending. Other applications
retain their previous counts and verdicts. No timing was run.

Exact next step: inspect generation.exit, load-driver.exit, end.utc,
gen/*/gen.json, frames.json, *-comparison.txt, *-claim.json, *-vlog.txt and
load-results-all.json under the raw path. Expected completion around08:43Z on
2026-12-06 depends on generation/guest completion. Use vlog.py for log summaries.
If a named representative gains, wt.sh land xtetlimit84, then cover only the
other twelve requests still without acceptance. Otherwise save and drop with
wt.sh after preserving the new refusal/frame/generation evidence. Remove scratch
only after its consuming step ends. The worktree was created around08:17Z;
land or drop before its three-hour TTL. The running job is the remaining work.
