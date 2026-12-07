atetframe263 continuation of atetframe261: fixed native stack release prefix.

Candidate commits: a7da7f68dd Enumerate fixed native stack release offsets at compile time; 5ae22834ce Terminate fixed native stack release at the clipped prefix end. Generated source commit: 5ae22834cee8d14160bf19568474053390d1b06b. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to the target native code. The clipped fixed release uses compile-time offsets and ends at the first excluded byte. Ordered independent byte reads, signed-wrap behavior and intersecting tags are preserved. All 28 focused tests pass, including 27,204 release comparisons. The initial package-form test invocation had two import errors; the suite passed with PYTHONPATH=kprog/arm64.

Retained B at 5a8871ff1c remains refused: processed 16,777,217; first refusal B125791, paired restore P0x18e8. Exact-object diagnostic coverage validated. Each instruction count stays with its object and source commit.

| Native region | Visits at 4778e5856e | Visits at 5a8871ff1c |
| --- | ---: | ---: |
| 0x1978 | 3157672 | 3212632 |
| 0x1968 | 2206545 | 1777244 |
| 0x196c | 1864560 | 1652504 |

At the leading P0x1978 site B78818, retained tail states show ten R5 cursor forms (recorded examples 80 through 136 by 8) and ten corresponding R6 arena offsets (recorded examples 224 through 280 by 8). Incoming state records cover the retained rotating log; the instruction counts cover the complete diagnostic run. The diagnostic was collected once; the ordinary indexed refusal is unchanged.

The c649b70351 candidate measured 584 B and was saved and dropped after frame preparation. The 5ae22834ce candidate generated successfully in 432.4 seconds, with 488 B frame and 250175 instruction slots. bsame reports a different B. vindex claim exit 1 reserved its single first load. Loads use verification commit c65d03ba6587a59916d4e33853e8757c12664b10, a 16 GiB guest and the retained kernel. Generation alone had the 6 GiB process limit.

State: saved-and-dropped. Indexed new verdicts: ['refused']. Error: none.
Named application counts before -> after: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts remain with the coordinator census.

Exact next step: Read complete.json, load-results.json and post-BZEDvA.context.vlog.txt once after completion. A refused changed B keeps its indexed verdict. Use its first refusal instruction and the retained exact-object evidence to specialize the leading release value to one form while preserving ordered independent reads, tags and native stack semantics; generate only post-BZEDvA, compare with bsame.py, claim and load only a newly reserved changed B. Do not repeat the current claim, load or diagnostic.
Background jobs: {'load-server': '1113441', 'completion': '1117383', 'generate': '1105220'}. Generation PID 1105220 has exited successfully. The completion driver collects the existing Spark result, indexes its verdict, lands atetframe261 on acceptance or saves and drops it on refusal, then commits this receipt. The load result is expected within 5-15 minutes of Spark dispatch. Raw outputs: /workspaces/kprog-raw/atetframe261/atetframe261-001-result.tar.gz, load-results.json, complete.json and completion.log. Relay request: spark-relay/req/atetframe263-1.sh; it is never resubmitted. The request was still queued with no relay response when this session ended. Worktree: /var/tmp/kprog-worktrees/kprog-atetframe261, created at 04:14Z, TTL at most 3 hours. The completion driver has a 15-minute collection deadline and drops the worktree on a collection error. If collection times out, preserve the claim and collect the existing archive when available.
Blockers: named request remains refused.
