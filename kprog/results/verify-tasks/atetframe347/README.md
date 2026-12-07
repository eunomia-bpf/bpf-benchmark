atetframe347: first checker invocation for post-BZEDvA.

State: first invocation result indexed; exact next production step recorded.

Prepared archive: /workspaces/kprog-raw/atetframe344/atetframe344-001-input.tar.gz; runtime prefix kprog-raw/atetframe344; phase atetframe344-001; fresh Spark directory /home/yunwei37/kprog-verify/atetframe347; 16 GiB guest. Pod address 10.42.1.20 was read for this launch. Lookup returned match=false and claim returned reserved, exit 1. The earlier atetframe342 load-error observation remains preserved.

Candidate production f48d41c661; generated source 38d9aa56e153c2cefb166d5474210499176a434e; saved chain /workspaces/kprog-raw/atetframe340/candidate-commits.txt. B is unchanged from the prepared archive (retained bsame digest d4d5ff48dbefbedcf3e010ba00af454a7990e38d2e8e814be80a0cb72ad2e05d). Direct frame 472 B; rounded chain 480 B. This task makes no production change and performs no generation. The archived verify_guest.py hash is 5f2243a444c04d8624817d02b8d9ebf654d03d5c41fafe189857874c2f9601e7; the path last changed at 42fcceacadeccb063f960d8a1beeaca6b036c403. verify-b sha256 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application-wide counts belong to the coordinator census.

Verdict: refused; processed 4584887; first refusal {"B": 94770, "opcode": 165, "registers": 8, "offset": 1, "immediate": 100, "source": {"B": 94770, "file": "/var/tmp/kprog-tmp/atetframe340/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-ab923147066bc826a09e4744d073bf07a726fedd503832b82e97cbec2fee185a-ig5hzgqw/generated/trusted_arm64.bpf.c", "source": "        int __a64_byte_compare_end = __a64_byte_compare_bound < 100ULL ? (int)__a64_byte_compare_bound : 100;", "line": 20640, "column": 38}, "P": null}; jumps None. Earlier f18d24b0de: B94715/P0x1b64, processed 3700962. Each verdict stays with its B and source commit.

Background PIDs: {"load-server": "1746379", "completion": "1747944"}. Expected output /workspaces/kprog-raw/atetframe347/atetframe344-001-result.tar.gz and completion-state.json. The transfer server and collector have 30-minute deadlines after launch; the relay normally dispatches in about 30 seconds, and guest completion depends on the checker.

Next: Read instruction-evidence.json and vlog.txt once. Restore the saved atetframe340 candidate chain in a fresh wt.sh task worktree and change the next native value at the measured instruction while preserving full-width native semantics and NZCV. Generate only post-BZEDvA, record frames, compare with bsame.py, and claim/load a different B once if the rounded chain is at most 512 B.

Blocker: none for collection; the next production step is recorded above.
