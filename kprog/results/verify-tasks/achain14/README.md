# post-pG39bL join liveness continuation

Named arm64 Tracee cohort: accepted 0/1 before and 0/1 after; refused 1/1 before and 1/1 after. Application totals remain with the coordinator census. One changed B was generated, compared with bsame, claimed, loaded once and indexed as refused. Production changes landed: zero.

## Candidate and result

Task-worktree commit 204c3b8c7e, Preserve arm64 live values while clearing dead state at joins, contains 246 additions and 5 deletions across three production/exception files, including restored achain6/13 work. No tests were added. Generation records base f0920820b5; its production content was committed unchanged afterward as 204c3b8c7e. The verification driver is unchanged at that candidate commit. verdict.json keeps both identities and the B hash.

The earlier dead-register pass skipped the whole native function because its calls include memset. The candidate retains all GPRs at unknown calls and exits, and computes native register liveness across the function. It covers 418 joins and 3,221 dead-register assignments. At P0x2a30 its dead set is x0,x2,x10,x12,x21,x28; at P0x2a44 it is x0,x2,x21,x28. Native values read later remain represented. Python syntax compilation and whitespace checking passed; generation completed successfully.

bsame reported different from the retained field-join B. vindex granted the first load and recorded its refusal. B at 204c3b8c7e has SHA256 c8f45c604b0a654ce333138c172e0022fa167b5113e7ce93264f53cd8b3813b6. Its ordinary load refused at B15844 after 16,777,217 instructions, stack depth 512, max_states_per_insn 69, total_states 1,668,880 and peak_states 11,442. Earlier B verdicts remain attached to their original objects and source identities.

## Retained diagnostic evidence

The field-join diagnostic planned by achain13 had no running process or remote directory. Its permitted capture completed here on Spark1, preserving the indexed ordinary refusal. The archive is /workspaces/kprog-raw/achain13/achain13-diagnostic-result.tar.gz. The retained rotating log contains 421,324 instruction records over 6,605 indices. B20570/B20571/B20572 each occur 1,431 times; BTF maps them to line 53, bpf_for(next, 0, limit), in the bounded byte-copy helper. The samples identify a copy-iterator hotspot in that B. They do not establish that scalar identity alone explains the processing limit.

The original join state differences and direct-read witnesses remain in /workspaces/kprog-raw/achain13/state-summary.json, state-liveness.json and field-read-evidence.json. Their helper stack witnesses are conservative may-read results. A direct witness identifies fp-416 at B19299 and B19372, fp-480 at B19301, fp-328 at B19392 and fp-448 at B19399 as later reads; helper-only witnesses do not prove a P-level read. R0-R3 and fp-408 at B19299 are dead before redefinition; R0-R1 at B19372 are dead. The candidate uses native GPR liveness to avoid treating those helper approximations as definite source reads.

## Saved implementation

The candidate gained no acceptance and was dropped with wt.sh. Its commit and patch are saved at /workspaces/kprog-raw/worktrees-saved/kprog-achain14-20261205T150024Z/. The precommit snapshot also remains at /workspaces/kprog-raw/achain13/achain14-production.patch. The task worktree has been removed. The exact next step and active capture are recorded in result.md.
