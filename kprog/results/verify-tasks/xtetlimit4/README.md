# Native short fill interval

Tetragon named cohort: before 0 accepted / 14 refused. All fourteen requests share the native and metadata identity retained in xtetlimit2/input-equivalence.json.

P at 0x2205 decrements RAX; the unsigned comparison at 0x2208 and cap at 0x220e leave RAX in [0,3]. The 32-bit self-move zero extends it, and 0x2215 constructs RDX=4*RAX+4 in {4,8,12,16}. The fill at 0x2224 writes RSP+64 through at most RSP+79. This source path has a finite destination interval.

Retained candidate 39fb259634 remains refused at B62130, 36,385 processed instructions, 488-byte frame / 512-byte rounded chain. Its first chunk retains the count 4..12 on the recorded path. After iterator destruction B61843 copies the count to R1; B61845 returns to B61808; B61809 compares R1 and R7 with the same scalar id. A later explored re-entry has an unrestricted count, and B61812 subtracts two copies of it into an unrestricted remaining length. The recorded byte-store interval becomes 208..0x7fffffffffffffbe. The corresponding source fill has at most sixteen bytes. See source-interval.txt and retained-widening.txt.

Candidate 608cfcdd8d restores the saved numeric chunks. Its generated B compares same to xtetlimit2/gen4, so the indexed refusal is reused with zero load. Candidate 53e7a358da explicitly ends after length<INT_MAX; loop-identity.txt records its equality to the native byte enumeration, including the full unsigned count domain. It adds no refusal and leaves P unchanged.

Raw evidence: /workspaces/kprog-raw/xtetlimit4/. Verification uses the task worktree and one shared request representative; requests.tsv identifies the retained identity. Generation has its own 6 GB limit, and the guest driver runs outside it.
