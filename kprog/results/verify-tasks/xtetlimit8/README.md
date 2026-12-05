# State capture for the Tetragon range-tag candidate

Named application: x86 Tetragon, 14 requests sharing post-13aOPX's B.
Before: 0 accepted / 14 refused. After this session: 0 accepted / 14 refused.
The retained B at ee0dd7b5d62ca61b5a216728ebbd64ce9a15723e stays refused at B64357/P 0x22f0 after 16,777,217 processed instructions.
Frame 496 bytes; rounded call chain 512 bytes.

Restored candidate: de618c8a703ab6fce9e3c07dd9ac5f75fe4c32fe.
Production delta remains +52/-13 lines and two freeze evidence rows, inherited from ee0dd7b5d6.
No new production transformation was made or landed in this session.
Capture tool source commit: 3b8a3a95163aa55de80c262806d3c9cb065cd04f; source.json records hashes and retained B identity.
The single diagnostic uses the retained B from /workspaces/kprog-raw/xtetlimit7/gen, with its original requests and inner-map shapes.
Its result is diagnostic evidence next to the existing indexed verdict.

Capture PID: 53279; started 2026-12-05T17:46:59Z; estimated completion 2026-12-05T17:53:59+00:00.
Raw files: /workspaces/kprog-raw/xtetlimit8/diagnostic/{run.log,full-state.log.gz,histogram.json,diagnostic-summary.json,analyze.log,analyze.exit,exit,complete.utc}.
The estimate follows the prior capture's five-minute duration plus analysis and compression.
The runner uses CPUs 8-11 and a 16 GiB guest, outside the generation-only 6 GiB limit.
The runner analyzes the twelve most-visited instructions, samples differing state values, maps B to P through BTF line information, and compresses the full-state log afterward.
