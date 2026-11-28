Cilium closed at 23:27:50Z with application status `error`: endpoint creation
returned HTTP 500 after its initialization deadline. The wrapper case returns
0, so that wrapper status does not describe the application outcome.
The baseline result is retained; `post_rejit` is null and supplies no native
workload measurement. The shim records 33 completed native replacements and
zero native-load failures before shutdown.

The activated ARM Cilium binary passes 330,000,000,000 nanoseconds to
`context.WithTimeout` in `WaitForFirstRegeneration`. Its three constant-building
instructions are retained in the archived disassembly and match the source's
330-second constant. The agent logs the endpoint request at guest wall time
221.192356192, the wait at 221.313320320, successful regeneration at
602.149026144, and the deadline error at 602.266985168 seconds.

The 33 matched per-thread load-to-replacement intervals range from
0.247866 to 31.111723 seconds. They include kernel loading and native
compilation; concurrent intervals are not additive wall time. The evidence
supports a startup-latency explanation under TCG, without demonstrating a
particular compiler defect. The timeout and frozen workload stay unchanged.

`evidence.json` retains all original application counters, the error and load
timeline. `raw-records.tar.gz` retains the six original result files, case
console, activated-binary disassembly and build information. Every member was
compared directly with its original. The remaining cases continue in the same
frozen check; this failed case remains part of its outcome.

After publication, the two standalone disassembly/build-information copies
were retired following Git-byte comparison of the archive and a second direct
comparison of every member. Their complete contents remain in the archive;
`diagnostic-retirement.json` records the operation. Case originals were retained.
