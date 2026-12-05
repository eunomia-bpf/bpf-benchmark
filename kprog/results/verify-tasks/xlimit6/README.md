# Tracee signed-branch flag lowering

Tracee named-cohort counts remain 0/2 accepted and 2/2 refused. Both B generated at 7d955c3c3f now have retained refusals. post-LSEu4v was compared with its retained B using bsame.py, claimed, loaded once with the worktree verification launcher, and registered with index add status 0. post-g3rXmG already had a completed first load and successful index registration; the two-request driver reused that verdict with claim status 0. verdicts.json binds each result to its object, source commit, context, verification-tool commit, and log.

| Request | B instructions | Terminal B | Processed instructions | Stack bytes | Total states | Peak states | Max states per instruction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| post-LSEu4v | 564096 | 222425 | 16777217 | 512 | 1267598 | 35509 | 31 |
| post-g3rXmG | 157587 | 144650 | 16777217 | 416 | 1136163 | 10890 | 106 |

The checker reports its processing limit for both B. instruction-evidence.json retains terminal instruction context and source-mapped upstream joins. post-LSEu4v reaches a four-predecessor join at B222422 three instructions before the terminal B. post-g3rXmG has a two-predecessor direct signed-branch join at B144642, preceded by joins at B144601 and B144597. The retained terminal path contains register TEST type dispatch before the direct signed branch. These observations identify a lowering candidate; the retained logs do not establish the dominant cumulative state-growth join.

Candidate 4b5f19cd78 reuses the existing conservative flag-overwrite recognizer. A register-only TEST can be omitted when its adjacent direct signed branch reads the unchanged register lane and both successors overwrite all relevant flags before any flag consumer. External entry into the branch keeps the original TEST. Unknown control flow, calls, partial flag writers, cycles without an overwrite, and memory-dependent overwrite instructions retain it. The TEST handler only computes flags for this register-only case; its register and memory behavior is unchanged. Design.md:134 specializes the faithful interpreter to P, compiles C to B, and submits B to the stock verifier.

The candidate changes one production file by +11/-2 lines. Eight flag-liveness unit cases passed. Native-site checks passed for 747 direct signed branches and 603 omitted TEST sites in post-LSEu4v, and 255 direct signed branches and 208 omitted TEST sites in post-g3rXmG. Alternate branch entries retain the TEST. Python syntax and diff whitespace checks passed. Check scripts and full site addresses are retained under /workspaces/kprog-raw/xlimit6/.

The candidate is committed in /var/tmp/kprog-worktrees/kprog-xlimit5 and remains unlanded. Pipeline PID 595211 generates only the two named requests from that worktree with two workers on CPUs 8-19 under 6 GiB per process. It then compares each B against the most recent retained B, claims changed B, reuses an indexed verdict when present, loads each newly claimed B once, and adds the verdict. Raw logs and B are on the PVC. Expected finish is 2026-12-05T07:54:25Z (estimate). result.md gives the exact continuation.
