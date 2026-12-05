# Tracee arm64 candidate load recovery

Request: post-pG39bL. Accepted before: 0/1. Accepted after: 0/1.

Candidate source and verify commit: 19d88126e5a2a218780ee4fbb67c140595a1bba1. Production lines changed this session: 0.

The inherited driver stopped at an input manifest lookup before starting the candidate guest. Recovery corrected its task HTTP port, verified the candidate input archive identity and launched the first checker load under the existing achain16 claim. At 15:59Z Spark1 driver PID 1687335 and guest launcher PID 1687336 were running. Output was expected around 16:01Z.

The complete handoff, original failure, archive identity, paths and next collection command are in result.md. Production landing awaits that first verdict.
