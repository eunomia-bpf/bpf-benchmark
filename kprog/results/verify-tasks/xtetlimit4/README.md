# Native short fill interval

Tetragon named cohort: before 0 accepted / 14 refused. All fourteen requests share the native and metadata identity retained in xtetlimit2/input-equivalence.json.

P at 0x2205 decrements RAX; the unsigned comparison at 0x2208 and cap at 0x220e leave RAX in [0,3]. The 32-bit self-move zero extends it, and 0x2215 constructs RDX=4*RAX+4 in {4,8,12,16}. The fill at 0x2224 writes RSP+64 through at most RSP+79. This source path has a finite destination interval.

Retained candidate 39fb259634 remains refused at B62130, 36,385 processed instructions, 488-byte frame / 512-byte rounded chain. Its first chunk retains the count 4..12 on the recorded path. After iterator destruction B61843 copies the count to R1; B61845 returns to B61808; B61809 compares R1 and R7 with the same scalar id. A later explored re-entry has an unrestricted count, and B61812 subtracts two copies of it into an unrestricted remaining length. The recorded byte-store interval becomes 208..0x7fffffffffffffbe. The corresponding source fill has at most sixteen bytes. See source-interval.txt and retained-widening.txt.

Candidate 608cfcdd8d restores the saved numeric chunks. Its generated B compares same to xtetlimit2/gen4, so the indexed refusal is reused with zero load. Candidate 53e7a358da explicitly ends after length<INT_MAX; loop-identity.txt records its equality to the native byte enumeration, including the full unsigned count domain. It adds no refusal and leaves P unchanged.

Raw evidence: /workspaces/kprog-raw/xtetlimit4/. Verification uses the task worktree and one shared request representative; requests.tsv identifies the retained identity. Generation has its own 6 GB limit, and the guest driver runs outside it.

Candidate 53e7a358da generated a different B (comparison2.txt). Its single indexed load is refused at the processing limit: B66288, 16,777,217 processed instructions; 496-byte frame, 512-byte rounded chain. Before and after the named Tetragon cohort remain 0 accepted / 14 refused. The verification source pin and header digest are in source2.json; the request context and durable index entry are in claim2.json and add2.json.

The source interval proof remains P RAX=0..3, RDX=4..16 and destination RSP+64..RSP+79. The explicit short-chunk endpoint changes the recorded outcome from the retained B62130 interval refusal to the candidate's processing-limit refusal. Each B retains its own verdict.

A single diagnostic-only state capture for candidate 53e7a358da runs from /workspaces/kprog-raw/xtetlimit4/diagnostic/run.sh. It records a histogram and B-to-P mappings without changing the indexed verdict. diagnostic.json records its PID, start and expected output. The candidate is saved rather than landed because the named cohort has no acceptance gain.
