# xtetlimit85: bounded cursor candidate verdicts

The pipeline from xtetlimit84 completed at 2026-12-06T08:38:00Z. Both named requests generated successfully at b1449f073eb3d53a8a42f31df65578913d72d3d6. Comparison with retained xtetlimit81 objects reported different B for both requests. The stock checker refused post-13aOPX after processing 16,777,217 instructions against its 16,777,216 limit. post-1O5BCt reused the same indexed refusal: claim exit 0 (retained). Each frame is 496 bytes. This session made zero generations, claims, or guest loads.

| Application | Accepted before | Accepted after | Refused before | Refused after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/14 | 0/14 | 14/14 | 14/14 |

The two representatives remain refused (0/2 accepted). The other twelve requests retain their earlier refusals and were neither generated nor loaded. Other applications retain their recorded counts.

## Instruction evidence

The first recorded stop is B30808, `r2 += 280`, in the source record starting at B30806. Its BTF generated-source line 15533 is the stack-value reload at native P0x1efd (`mov r15, [rsp+0x10]`). Immediately preceding native instructions include the map lookup at P0x1ef5 and its result test at P0x1efa. `instruction-evidence.json` keeps the instruction encoding, BTF records, native disassembly, object hash and retained log tail. The target line matched exactly and uniquely in a local alignment with source rendered in memory from the retained proof object. Across all generated-source BTF records, 2,678 locally matched and two did not; the target match uses no offset. No reconstructed source tree or generated C file was saved.

The measured reason is exhaustion of the checker's global processing budget. B30808 is the stopping location. The retained tail does not establish which earlier region dominates state growth, so it does not justify a change to that reload or an interval narrowing.

## Source and verification identity

Candidate commits f4574e23cce7f3875f792e8ba0993d5dd27901d4 (factor bounded cursor advances without narrowing native comparisons) and b1449f073eb3d53a8a42f31df65578913d72d3d6 (account for direct call entries in the affine loop proof) remain unlanded. The gain criterion was not met. `wt.sh drop xtetlimit84` saved the commits and patch to `/workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit84-20261206T084454Z` and removed the worktree. There is no new production change in xtetlimit85.

The indexed verdict key is `68f95aac86d56adf77051185171e31d5c27f6107236ae3866fb4a4cb85ba3b2c`. Launcher source was b1449f073e; the guest verification script identity was 42fcceacadeccb063f960d8a1beeaca6b036c403. `verify-identity.json` records executable and script hashes. The original log remains in `/workspaces/kprog-raw/xtetlimit84/load-post-13aOPX/` and is included compressed here. Prior verdicts stay with their original objects and commits.

## Next step

Analyze the retained candidate B and the native CFG around P0x1cf5–P0x20fb to identify which live predicates are carried through the map-lookup comparison chain. Establish a measured state-growth location before choosing the next semantics-preserving lowering change; preserve the full comparison widths and keep the combined frame at most 512 bytes. Restore the saved candidates through a fresh task worktree only when implementing that change. No jobs remain running. No environmental blocker was found.
