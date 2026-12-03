# arm64 auxiliary stack storage

Checkpoint 2026-12-03T19:17:54.999942+00:00. The named cohort has 33 Tetragon requests and 16 Tracee requests, including accepted control post-NseALb. Counts are for this cohort; application-wide totals come from the coordinator census.

| Application | Before accepted | After accepted | After refused | Pending |
| --- | ---: | ---: | ---: | ---: |
| tetragon | 0/33 | 0/33 | 33 | 0 |
| tracee | 1/16 | 3/16 | 13 | 0 |

The landed production change preserves stack aliases through immediate arithmetic, joins copied pointer provenance from finite source words, and ends auxiliary lifetimes at complete aligned helper writes across all call alternatives. Representative storage starts at its first full write. Entirely unspecified entry-register saves use their architectural bytes; defined and typed saved values retain local representatives.

Design sentence: kprog/docs/design.md describes specializing a faithful target-ISA interpreter into B for the stock verifier. The final production diff is kprog/arm64/micro-prog/arm64_abi.py +36/-8 and kprog/verifier_range_shaping.h +3/-2.

Initial generation source is ceea4aa9c5baf37fa9f22b8bc4a642dfc8cdaba8. Production landed at 12709b2088e6ff368612aff8789231424e74fb35; production-commits.txt lists the six rebased commits. The final three requests generated in /var/tmp/kprog-worktrees/kprog-aframe25 at this landed source; that worktree was removed after generation. generation-records.json names each request source and executable hashes. The verification-tool commit used by these loads is c6db3ef927932077af2c9cbe7b9507c483d222f9; verify_guest.py last changed at 8991e944c9c63730bac0b60e84d43ad8ffc7a415. provenance.json records file hashes.

Every generated request is compared with its retained B using coordinator/tools/bsame.py. Executable-identical B keeps its retained verdict. Requests with identical native input, metadata, and entry reuse generation; programs.tsv names the loaded B whose verdict supplies each identical-B result. New B is loaded in the existing Spark KVM guest; load-identity-audit.json records the cross-request load identities. comparisons.json retains both original-baseline comparisons and the predecessor's comparisons with intervening candidates.

post-Rs1pDZ changes from a stack write refusal at fp-632 to accepted (568580 processed; stack 264). post-nTe0IC changes from a stack write refusal at fp-728 to accepted (413816 processed; stack 408). post-NseALb remains accepted (390482 processed; stack 400).

post-3JT6pR passes its earlier stack refusal and refuses at B194578 (R1 maximum beyond buffer_heap_map, value_size 4352, maximum offset 8183; 3860119 processed; stack 504). post-7Jk1zZ refuses at B6312 (R3 unbounded memory access; 28542 processed; stack 464). post-vSeBHs refuses at B46105 (R3 maximum outside allowed memory; 6731570 processed; stack 424). These range refusals remain separate from the auxiliary-frame correction; a P-side defect is not established.

Raw generation, comparisons, verifier logs, input-identity records, and transfer archives remain in /workspaces/kprog-raw/aframe22/. before-vlog.tsv and after-vlog.tsv preserve request log, verdict, refusal, B index, processed instructions, and stack depth.

The old worktree reached its three-hour expiry boundary during generation. boundary25.json records completing post-X3O2c5 before ending its generation manager, landing the verified gains, and resuming only the three unfinished requests from a fresh worktree. The new loads use the retained verification script from batch-301.tar.gz, whose hash matches provenance.json.

Completion: all 49 requests generated; 21 loads for 19 distinct B objects; 28 request verdicts reused identical B. First stack-write refusals: {"tetragon": {"after": 0, "before": 33}, "tracee": {"after": 3, "before": 10}}. Remaining stack refusals are listed in remaining-stack-refusals.json.

The final cross-request audit found two repeated loads: post-dAr0f5 is executable-identical to post-X3O2c5, and post-zL9Ezm is executable-identical to post-3almT5. The pre-load comparison checked each request against its own retained B and missed those two identities across different entries. Both load records remain in verdicts/. Future loads should compare the bsame canonical digest with every retained request before dispatch.
