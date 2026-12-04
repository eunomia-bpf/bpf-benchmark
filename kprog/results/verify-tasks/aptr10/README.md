# Arm64 stack-string values and range refusals

Landed d5ac98942b67eedc8b61b4873b95e777874d35fa. Tracee's checked subset improves from 8/15 to 10/15 accepted:
post-3rjXmg and post-bTxmEa gain; accepted-to-refused transitions: 0.
The retained 36-request cohort changes from 8 to 10 accepted. Other applications
received no generation or load in this task. Full application totals await the
coordinator census; these are task-cohort counts.

Eleven final B match retained B and keep their verdicts. Four distinct B received
one stock-verifier load each: the two gains and post-DtnFwf/post-rBe7PB, which
pass their original store-range refusals and reach the existing 16777216-instruction
analysis limit. Their current P instructions are 0xe5c (memset) and 0x1314
(byte store). programs.tsv preserves original and current refusing locations.
Two earlier writable-data candidates stop in the loader before bpf_prog_load;
they are recorded as load errors, not checker verdicts.

Pass 2 propagates an existing native terminating-zero fact across control flow,
invalidating it on overlapping stores, unknown aliases, calls with unknown writes
and SP ownership changes. A canonical copy reaching byte 15 has observed all
previous bytes as nonzero; its native final read therefore has value zero.
P's branches, counter updates and NZCV remain. post-HV0meE carries no established
terminating-zero/source bound; its frozen P keeps the original refusal at B6236.

The negative checks cover missing terminal zero, overlapping and unknown stores,
atomic stores, counter clobber, alternate entry, missing source states and SP
writeback. Two positive cases, sixteen negative cases and 4096 copy-value
comparisons pass. Generated C remains identical for all eight accepted guards
and the other five requests unaffected by the zero-tail change. All fifteen
renderings and relevant generation/loader/header inputs match across landing.
The final production diff is +168/-11 across three files. P, the kernel and
checker remain unchanged. No timing run occurred.

Actual verification driver commit: 508fd438b146880fc4b7de0b44b8087745cb7257.
verify-b SHA-256: 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c.
The four new verdicts were added to the shared verdict index. Generation source
commits and per-program identities are in programs.tsv and manifest.json.
evidence.tar.gz retains comparisons, generation/checker records, semantic checks,
production commits and the blocked writable-data patch. Short P/checker windows
are in refusal-context.txt.gz, native-source-context.txt.gz and the evidence archive.
Raw output: /workspaces/kprog-raw/aptr9/.
