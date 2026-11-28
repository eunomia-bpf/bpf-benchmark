The sole ARM root was activated at 2026-11-28T23:03:35.358267+00:00 from image `43f4b317480f`.
All 465 old-root records were compared to the published archive before retiring the old disposable root.
The frozen Makefile exported into the replacement root; no second base was kept.
All four activated runtime/init files match their canonical counterparts directly.
Both image IDs remain unchanged, including x86 `4ac11a36f634`.

`root-records.tar.gz` retains the complete export log and controller.
The original old-root records remain in commit `db2aeea64`.
The six-app frozen TCG check is the next step; no guest has run yet.
