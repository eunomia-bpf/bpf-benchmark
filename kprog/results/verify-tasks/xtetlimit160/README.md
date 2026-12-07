# Typed immutable frame restores

B generated at `61def45fbb` for request `post-13aOPX` was refused at B25634 / P0x211d after 16,777,217 processed instructions, with a 488-byte frame. Request `post-1O5BCt` retains the indexed refusal of the same B. `vlog.py`, instruction mapping, and frame analysis were read without another claim or load.

The source proof establishes an immutable full-word restore from frame offset -248 into R11 with scalar/map-value storage alternatives. Candidate `322e8d3ce1` keeps those alternatives explicit and uses constant tags for singleton source facts. Native restored bits and tags pass focused tests for split and unsplit saved storage. Seventeen focused tests pass in total.

The predecessor commits were restored in the task worktree, retaining master's singleton tag identities and frame-web packing during conflict resolution. The candidate follows design.md's faithful ISA interpreter specialized to the target program. The stock checker and native program are unchanged.

| Application / scope | Before | After |
| --- | ---: | ---: |
| Tetragon | 0/14 | 0/14 |
| Named representatives | 0/2 | 0/2 |

The new candidate has generation and compare/claim/load work running under PID 1234435. Detailed continuation, PIDs, source hashes, and output paths are in result.md and identity.json. No production commit from this task has landed. Raw evidence lives at `/workspaces/kprog-raw/xtetlimit160/`; the predecessor load used launcher commit `61def45fbb` and guest verification commit `42fcceacadeccb063f960d8a1beeaca6b036c403`.
