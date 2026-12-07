Tracee post-xKDiTz: native byte-width lowering

Production commits: e7238adb8d restores b3393e6e3c on the current master; ec691a20b0f118ddf8b57e1af20feaa0a433d902 represents the generic LDRB/recovered-zero result with an unsigned byte local. Ordered accesses, overlapping memory, both native exits, zero-extended exit register values, custom fault callbacks and NZCV are preserved. Fourteen focused native semantic tests pass. The production and verification source is ec691a20b0f118ddf8b57e1af20feaa0a433d902.

Measured predecessor heads: B52769/P0x4b7c (80 calls), B42472/P0x3ec4 (72), B48980/P0x4700 (72). Their differing values and agenerr176's B55133/P0x4938 (112), B56162/P0x4a54 (110), B54143/P0x481c (108) appear together in narrowing-evidence.json. At the heaviest head fp-72 differs between zero, scalar(), and scalar in 1..255. R8 varies between scalar(), the signed interval 0x8000000000000008..7, and 1..4094; fp-192 differs between 00?????? and 0m??????. Iterator and return-register differences are retained in the evidence. The predecessor B at b3393e6e3c keeps its refusal at B45538/P0x40a0, processed 16777217, frames 416 bytes.

Pipeline state: complete; status: refused; worktree result: 0. Rounded frame chain: 416 bytes. Comparison, claim and load results: records.json and instruction-evidence.json. Every changed B within the frame bound gets at most one claimed first load in a 16 GiB guest. Same B and retained or busy claims receive no load.

/workspaces/kprog-raw/agenerr179/results/agenerr179-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B52533	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=384+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their counts; none generated or loaded.

NEXT: Read instruction-evidence.json and its mapped first refusal. For a processing-limit result, capture this changed B once and compare its busiest heads with agenerr178 before choosing the next lowering change. Retain the indexed ordinary-load verdict.
Raw output: /workspaces/kprog-raw/agenerr179/. The generation and load pipeline has ended. The worktree was saved and dropped, or its remaining action is recorded in pipeline-state.json. Blockers: none.
