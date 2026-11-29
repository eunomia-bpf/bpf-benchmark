# Whole original inline LINK in the actual linked environment

The original LINK site executes in51 source steps: LR store and eager SP
read/setup/guards(35), actual word/tag table writes(10), and both original
loop exits(6). Literal reg30 skips stack release. The same current memory
supplies both actual linked initializer resources; all three real stores,
LR/word/token88 and CODE9/tag9 readbacks, final temporaries, initializer
traces, caller frame, access and allocation frontier are retained.

This is the whole original inline macro at site0x54, a local result.
Reaching the site from caller entry, interpreting CODE9 through loaded
native code, resolved helper/GOT addresses, native initial-byte binding,
and whole-state/program correspondence remain M5 work. No physical PC is
substituted for source token88 and no provider-purity premise is added.
The paper, design, runtime headers and benchmark are unchanged.

validation.json, the public queries and complete compressed logs describe
actual checks. All exact sources, failures, logs and publication records
remain in the raw proof directory. M6 follows completed M5 and recount.
