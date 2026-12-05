# xlsframe35: Tracee post-LSEu4v frame allocation

The previous candidate produced identical B and retained its refusal without a load. The measured baseline has a 520-byte entry and a 576-byte rounded call chain. The cell inventory identifies 184 bytes in volatile pointer representatives.

Candidate `24b4420d81` allocates those private representatives as ordinary locals. Its generation pipeline is running; no production change has landed and no new verdict is claimed.

Tracee named-request counts: 0 accepted / 1 refused before; 0 accepted / 1 refused after, with candidate generation pending. Other applications have zero generations and loads in this task.

See [result.md](result.md) for source commits, retained instruction evidence, running PIDs, expected output paths and the exact continuation step. [frame-cells.tsv](frame-cells.tsv) records every retained frame cell and its reference span.
