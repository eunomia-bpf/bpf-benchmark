# Tracee copy/fill continuation
Request post-3EJcuD. The predecessor completed byte liveness, generation, executable comparison and one indexed stock-checker load. Its receipt is retained at ../cptracee8/.
Candidate c3570c071e9b665a471324fb9d0866654c207acf has 141,209 instructions and a 488 B frame. Its indexed refusal is B140698 after 16,777,217 processed instructions. The index add record releases its claim. Production changes landed: 0.
At predecessor B138342, B138583 and B138585, fp-288 bytes 0..3 are live and bytes 4..7 have no reachable read before a write. First reads are B139168 and B139462. At B138347 all eight bytes are dead. All 745 frame address constructions use -16 or -1; the measured helper buffers do not alias fp-288. The preserved candidate clears whole private cells only when all their logical cells are dead. Both B-specific refusals remain recorded.
A single diagnostic capture of candidate c3570c071e started at 2026-12-05T17:50:03+00:00, with the unchanged verdict kept in the shared index. The driver uses the retained object, the original request, original map shapes, and verify_guest.py from that candidate. The guest runs on CPUs 8-11 with 16 GiB; no generation address-space limit applies to it.
Driver PID: 55414. Direct child at receipt time: ['55417   55414 S    vng']. Estimated guest finish: 2026-12-05T17:53:57+00:00 based on the previous capture's 234 seconds; analysis and compression follow.
Raw output: /workspaces/kprog-raw/cptracee8/diagnostic-cptracee9/. Files: driver.log, full-state.log (automatically compressed after successful analysis), histogram.json, verdicts/, exit, end.utc, analyze.log, analyze.exit. The diagnostic does not add or replace an ordinary indexed verdict.

| Application and scope | Before accepted/total | After accepted/total |
| --- | --- | --- |
| x86 Tracee copy/fill | 7/8 | 7/8 |
| x86 Tetragon copy/fill | 0/2 | 0/2 |
| arm64 Tracee copy/fill | 26/31 | 26/31 |
| arm64 Tetragon copy/fill | 0/2 | 0/2 |
| combined copy/fill | 33/43 | 33/43 |
| named request | 0/1 | 0/1 |

Counts are the retained scope counts from cptracee3/cptracee5, not a new application-wide census.

Exact next step: after analyze.exit exists, read histogram.json and measure repeated joins and varying storage states around B140698. Restore candidate c3570c071e with wt.sh in a new task worktree; begin at kprog/verifier_shaping.py functions reuse_frame_storage, split_scalar_storage and remove_redundant_word_identity. Preserve the low live bytes and P's static semantics. Generate only post-3EJcuD after a source change; compare with the retained cptracee8 object using bsame.py, claim the changed object, and load it once. Land only a gained acceptance. The blocker is the recorded processing-limit refusal. The diagnostic is the sole pending job.
