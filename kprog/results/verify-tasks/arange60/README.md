# Arm64 copy tail interval preservation

Candidate d41aeaec9291424f41b89e27e6cdf6ece281617c restores the saved source-certified copy-lowering chain and retains the low twelve bits of each 4/2/1-byte tail destination offset after address opacity. The certified relation is x0=M+R-N, with 0<=R-N+i<=4096-size at the corresponding store. The mask is an identity on that interval and preserves the effective source address, store width and byte value.

The address identity passed 1,523,840 tail-store cases. Both modified Python modules passed syntax compilation. The candidate has 558 additions and 18 deletions across five production/configuration files, including the restored chain; this session adds four lowering lines and one freeze-evidence row beyond the saved chain. No tests were added.

The two still-refused representatives are post-3JT6pR and post-7d0EC6 (Tetragon). Generation uses candidate d41aeaec9291424f41b89e27e6cdf6ece281617c; the verification code commit is c65d03ba6587a59916d4e33853e8757c12664b10. The generator wrapper retains generated C before normal scratch cleanup. Generation and follow-on workers are running; this receipt claims no new verdict or landed change.

Named cohort accepted/total: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. The other nineteen requests have not been generated. Existing verdicts remain attached to their original B and source commit.

Raw artifacts and all job logs are under /workspaces/kprog-raw/arange60/. jobs.json records the running process identifiers. Generation alone uses the 6 GB process limit. Guest loads run on the Sparks outside that limit. The follow-on driver compares with bsame.py, stops for an unchanged B or retained indexed verdict, claims each eligible B, packages request contexts and artifact identities, collects each first-load result and adds the verdict to the shared index.
