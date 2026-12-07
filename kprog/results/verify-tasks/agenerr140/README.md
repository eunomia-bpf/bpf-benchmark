Tracee full-word representative normalization

Candidate 60ba1829a8890c7ffc6729e71cc13f7e79c13ab1 restores 8b30b64c18. The leading loop is B19608 / P-region 0x2d44: 769,154 exclusive visits and 66 observed incoming states. The maximum field form count is four, tied by fp-32 and fp-248. The selected fp-32 is cell3 for native SP40, written by P0x2c4 and P0x1138 and later read at B19816 / P0x2dd8. Live scalar values stay unchanged. A full-word store now sets its unused auxiliary representative to zero when its tag selects native bytes or stack/return payload coordinates.

All 66 observed incoming states pair fp-32 with fp-104 tagword 11 (saved scalar). Its four forms are live scalar intervals. Native P0x40 looks up args_map, and P0x48 loads x20 from value offset0 before P0x2c4 saves it. This candidate leaves these forms unchanged; it canonicalizes only inactive full-word representatives elsewhere. No equality of those active intervals was established.

Validation: 94,080 differential store cases preserve architectural bytes, tags, payloads and all observable representatives.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals come from the coordinator census.

Pipeline error: subprocess.CalledProcessError: Command '['python3', '/workspaces/kprog-raw/agenerr140/dispatch.py']' returned non-zero exit status 1.


Frame: {   "section_frame_bytes": {     ".text": 0,     "kprobe/trusted": 392   },   "method": "Direct R10-relative BPF memory offsets" }

Raw output: /workspaces/kprog-raw/agenerr140. PIDs {"generate": "1034703", "loadserver": "1035248", "pipeline": "1035730"}. Expected output: generate.done, dispatch.done, records.json, agenerr140-000-result.tar.gz and pipeline.done or pipeline.error. Remote directory: /home/yunwei37/kprog-verify/agenerr140. Deadline: 2026-12-07T03:56:05.189148+00:00. Only generation has a 6 GiB limit; the guest has 16 GiB. Workspace pod address 10.42.1.20. Previous server PID1003674 was already absent when checked; this pipeline stops its own transfer server after collection.

NEXT: Read generate.done, run dispatch.py once, collect a reserved changed B once, then land on acceptance or save and drop on refusal.
Blockers: inspect pipeline.error before continuing.
Recorded 2026-12-07T03:33:30.332903+00:00.
