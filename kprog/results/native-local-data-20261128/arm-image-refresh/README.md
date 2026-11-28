The existing ARM image was replaced by `43f4b317480f` at 2026-11-28T22:59:42.226773+00:00.
All image commands returned 0; all 121 payload entries (240419253 bytes) match the canonical stage/linker/loader directly.
The old image is retired; x86 remains `4ac11a36f634`.

`controller.json` records the exact commands and image identities.
`image-records.tar.gz` retains all logs/controller; every member was compared to its original.
The exported ARM root and functional guest have not changed yet.
Old-root raw records are published separately in commit `db2aeea64`.
