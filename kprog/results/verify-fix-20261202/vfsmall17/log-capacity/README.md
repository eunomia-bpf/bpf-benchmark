# Verification diagnostic capacity, 2026-12-02

The restored loop-layout and branch-free rotate candidate returned ENOSPC
with a closing summary of 2,162,871 processed instructions, 16 stack bytes
and 75,571 total states. Its 16 MiB caller log contained only closing statistics.
That recorded attempt retains its result.

The verification utility now supplies a 512 MiB log buffer to its one stock
load. It retains all instruction bytes, load attributes, log level and flags.
The loader receives the final log tail, and the utility records the kernel's
required log capacity. build-verify.sh records its static-library link command.
The loader library and checker sources retain their existing contents.

All 388 retained original B controls were loaded once with the changed utility;
all 388 verdicts match the earlier control run. comparison.json identifies every
program and verdict. source.txt records the tool source and binary hashes.
control-logs.tar retains every control log and verdict.
