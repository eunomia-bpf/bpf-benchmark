# Completed x86 kernel selftest sweeps

Followed the newest perf/resume-msg order, COORDINATOR 2026-11-30T04:17Z
(verification only), which supersedes todo.md section 0's 11-28T15:52Z plan.
The stock kernel, source and performance reference remain unchanged.

Stock `test_progs` completed: `Summary: 592/5266 PASSED, 615 SKIPPED, 106 FAILED`,
suite exit 1 / Make exit 2. Missing ping and device resources, kernel-context
mismatches and every other diagnostic remain in the full archive. These are
actual outcomes; no test was removed to improve the count.

The five-step sweep's collector exited 0, with 345 compiled C entries attempted
from the 1917-row catalog (657 C / 1260 assembly). It submitted 316, installed 37,
rejected 28 at the verifier, failed 251 in generation and 29 in resource setup.
Only 2 positive programs completed native TEST_RUN. The 36 positive installs
and 1 installed negative are separate outcomes. Assembly and uncompiled C rows
are not claimed covered. The installed negative's full receipt is also retained
in five-step-selftests-20261130/negative-acceptance; safety investigation remains
open. Collector exit 0 does not establish passing annotation agreement.

All original raw directories remain on /workspaces. collection.json lists every
file's SHA256; each split zstd tar was fully decoded and every member compared
byte-for-byte by digest against that list. Concatenate each prefix's parts in
lexical order, then `zstd -dc | tar -xf -` to read a copy. The first collector
failed while decoding non-UTF-8 console bytes; the retry reuses and verifies its
already complete archives, and extracts only the ASCII Summary line for the
summary. Both collector logs are retained.
