atetframe347: first checker invocation for post-BZEDvA.

State: first checker invocation reserved; Spark relay submitted.

Prepared archive: /workspaces/kprog-raw/atetframe344/atetframe344-001-input.tar.gz; runtime prefix kprog-raw/atetframe344; phase atetframe344-001; fresh Spark directory /home/yunwei37/kprog-verify/atetframe347; 16 GiB guest. Pod address 10.42.1.20 was read for this launch. Lookup returned match=false and claim returned reserved, exit 1. The earlier atetframe342 load-error observation remains preserved.

Candidate production f48d41c661; generated source 38d9aa56e153c2cefb166d5474210499176a434e; saved chain /workspaces/kprog-raw/atetframe340/candidate-commits.txt. B is unchanged from the prepared archive (retained bsame digest d4d5ff48dbefbedcf3e010ba00af454a7990e38d2e8e814be80a0cb72ad2e05d). Direct frame 472 B; rounded chain 480 B. This task makes no production change and performs no generation. The archived verify_guest.py hash is 5f2243a444c04d8624817d02b8d9ebf654d03d5c41fafe189857874c2f9601e7; the path last changed at 42fcceacadeccb063f960d8a1beeaca6b036c403. verify-b sha256 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application-wide counts belong to the coordinator census.

Background PIDs: {"load-server": "1746379", "completion": "1747944"}. Expected output /workspaces/kprog-raw/atetframe347/atetframe344-001-result.tar.gz and completion-state.json. The transfer server and collector have 30-minute deadlines after launch; the relay normally dispatches in about 30 seconds, and guest completion depends on the checker.

Next: Read completion-state.json and completion.done. The existing atetframe347 claim belongs to the submitted first checker invocation. Collect its output before any new claim or load. The detached collector indexes the result and updates this receipt.

Blocker: the checker result is pending.
