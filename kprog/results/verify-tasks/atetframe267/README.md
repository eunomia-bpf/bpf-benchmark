atetframe267: helper stack-release constant arena coordinates.

Commits:
42d1a215ba — Retain constant-address stack release candidate dependencies (13 files, 2863 insertions, 336 deletions; source dependencies and focused tests restored from saved 9505c338f5).
335e4e7ba1 — Use constant arena coordinates for helper stack release (3 files, 32 insertions, 17 deletions; production macro, boundary test and freeze evidence).
Generated source commit: 335e4e7ba198721357234d9e26f8cd37bd89e1f4. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to the target native code. The helper release enumerates constant byte coordinates, preserving clipped endpoints, ascending independent environment reads and intersecting scalar tags. All 29 focused tests pass, including generic endpoint pairs and fixed-release signed-wrap cases.

Prior B at 9505c338f5: refused at B21395 / P0x195c after 16,777,217 processed instructions (limit 16,777,216), frame 488 B. BTF maps it to the second bpf_map_lookup_elem call before compare P0x1960 and restores P0x1968. The byte store is in helper stack release, with R1=64, R3=arena+203 and R2 a fresh unspecified 64-bit scalar. The changed lowering gives each byte one constant arena coordinate; byte domains remain 0..255. Evidence: instruction-evidence.json and native-region.txt. The retained verdict was summarized once and received no new claim or load.
Retained exact-object diagnostic for B at 5a8871ff1c: P0x1978 visits 3,212,632; P0x1968 visits 1,777,244; P0x196c visits 1,652,504; processed 16,777,217. Its B78818 state tail has ten cursor and arena-offset forms. These visits belong to that B only.

State: generation-running. Error: none. New indexed verdicts: [].
Candidate direct frame: pending B; instruction slots: pending. Comparisons: [].
Named application counts before -> after: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts remain with the coordinator census. Verify source commit: c65d03ba6587a59916d4e33853e8757c12664b10.

Exact next step: Read complete.json and post-BZEDvA.context.vlog.txt once. Preserve the indexed verdict. If refused, map its first refusal with the candidate BTF and native proof, then specialize the measured interval, type or value form with native semantics kept and frame <=512 B. If collection is pending, collect the dispatched result with collect.py using its existing claim; do not dispatch or load it again.
Background PIDs: {'completion': '1148620', 'generate': '1147700'}. Raw outputs: /workspaces/kprog-raw/atetframe267. Generation expected by 05:10Z (started 04:51Z); a reserved first load is expected within 5-15 minutes after relay dispatch. Generation alone has the 6 GiB limit; Spark load uses a 16 GiB guest and the retained kernel. Workspace pod address: 10.42.1.20.
The completion driver measures the frame, compares B with 9505c338f5 using bsame, claims once, dispatches only a reserved first load, collects and indexes, lands on acceptance or saves and drops on refusal, and commits an updated receipt. A same comparison retains its indexed verdict without a load. A retained or busy claim stops before dispatch. Its total deadline is 35 minutes; an error saves and drops the worktree. Worktree created 04:45Z; TTL <=3h. Relay request is spark-relay/req/atetframe267-1.sh.
Blockers: named request has no landed acceptance.
