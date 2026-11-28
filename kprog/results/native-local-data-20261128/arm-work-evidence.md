The first frozen ARM TCG case on image `43f4b317480f` completed at 23:12:52Z:
OTel's case exit is 0 and application status is `ok`. All thirteen native
replacements complete with zero load failures. Both programs with measured
post-phase activity have native IDs: scheduler tracepoint 43 (34 calls) and
profiler entry 45 (578,664 calls).

Both phases use the same ten worker configurations: two each for Python, Ruby,
Node.js, Perl and PHP. Every worker returns 0 and retains its operation count,
elapsed time and sink in the original output. Worker commands request ten
seconds; recorded durations include interpreter startup and reach roughly
thirty seconds under TCG. These remain functional diagnostics. No performance
or exact dynamic-unwind parity conclusion follows from these observations.

`arm-otel-result.json` retains the complete program counters and workload output;
`arm-otel-raw.tar.gz` retains the six original result files and the completed
case console. Every archived member was compared directly to its original.
BCC and the remaining four applications are still in the same default check.
