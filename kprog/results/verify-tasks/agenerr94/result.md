Candidate 7358d28a0d — Lower the bounded arm64 fill tail as explicit byte stores (not landed).
Tracee named cohort 2/3 -> 2/3 recorded; post-xKDiTz 0/1 -> 0/1 recorded.
Measured launch error: Spark worker could not open load.py; initial downloader did not execute because its heredoc stdin was replaced by /dev/null. No guest log, archive, or verdict JSON returned.
Corrected diagnostic agenerr94-1 completed. Guarded relay agenerr94-2 submitted: upload any existing archive, otherwise start the first guest load with 16 GiB under the retained agenerr92 reservation. No regeneration, new claim, or duplicate load.
Background: pipeline PID 412739; transfer server PID 410694, port 44983 (command lines checked). Spark recovery PID is reported by agenerr94-2.out and saved as /home/yunwei37/kprog-verify/agenerr92/worker94.pid.
Expected outputs: /workspaces/kprog-raw/agenerr92/agenerr92-000-result.tar.gz, records.json, pipeline.done, finalize.done/error. Relay dispatch is normally about 30 s; guest finish time is unknown.
Next: read spark-relay/res/agenerr94-2.{out,rc}; then resume after the result archive exists and read finalization output. Acceptance: confirm landed source, record cohort 3/3. Refusal: read refusal-instructions.json and vlog-summary.txt and record B instruction/native P mapping. Do not claim or load again.
Blocker: corrected recovery relay pending; no semantic verdict yet.
