# Tracee byte-tail candidate first-load recovery

Candidate source and verification source: 7358d28a0d279cbc6fa29e53e778191aa635efad. Request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz. Tracee named cohort: 2/3 -> 2/3 recorded; request: 0/1 -> 0/1 recorded pending its first verdict.

The corrected diagnostic agenerr94-1 reports worker.log (110 bytes): the worker could not open /home/yunwei37/kprog-verify/agenerr92/load.py. The initial script redirected the Python heredoc from /dev/null, so its download did not execute. The diagnostic reports no result archive or completion file, and no verdict JSON. This is a launch error before guest execution, with no semantic verdict.

Read-only index lookup returned match=false for key 629e20300c1a73fee000950803b5df9e599c69ae15ae7845fac1b1c78de8f805. The existing agenerr92 reservation is retained for its first actual load. The previously generated B and bsame comparison remain unchanged: different, executable relocation section. No regeneration or additional claim was made.

Relay agenerr94-2 runs the saved recovery script /workspaces/kprog-raw/agenerr94/recover.py. It uploads an existing archive if present; otherwise it requires the measured missing-script error, no guest log, no verdict JSON, and no prior recovery PID before downloading the worker and launching it with 16 GiB guest memory. Generation memory limits do not apply to this guest. The worker uses the existing archive, request, and index reservation. Its stdout is worker94.log and its PID is worker94.pid under /home/yunwei37/kprog-verify/agenerr92 on spark1.

Existing completion pipeline 412739 and transfer server 410694 were checked against their command lines. They continue collecting the first result at /workspaces/kprog-raw/agenerr92/agenerr92-000-result.tar.gz. complete.sh collects and indexes the verdict, then finish.py lands acceptance or saves and drops refusal. Raw evidence and corrected relay scripts are retained.

Next: read agenerr94-2.{out,rc}. If launched, resume when the archive or pipeline.done exists; read records.json and finalize.done/error, with no further load. For acceptance, record the landed source and cohort 3/3. For refusal, retain the indexed verdict, read refusal-instructions.json and vlog-summary.txt, and record the first B instruction with its native P mapping. For a recovery assertion, inspect the exact reported existing artifact before proceeding.
