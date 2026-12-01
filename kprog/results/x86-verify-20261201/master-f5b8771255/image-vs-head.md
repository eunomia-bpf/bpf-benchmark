# Image used by the finished runs versus HEAD (checked 2026-12-01 ~14:35Z)

The runs tetragon 115630_811255, cilium 130458_865010, katran 131259_535375 and bcc 131620_072640 used image `sha256:c26feb21d99087aa2d1c8bc3cab018ac8510333edb5c62d085eec9f45535061e` (built 11:54Z from master f5b8771255; `image-receipt.json`: 119 staged native P files unchanged, 112 native P equal to the d295 producer manifest).

Packaged generator files against HEAD 57802c5896 (sha256 of the file in the image service payload against HEAD):
- kprog/trusted_service.py: equal
- kprog/x86/packet_bounds_ir.cpp: equal
- kprog/x86/x86_sim_inline.h: differs (commit 5fe600ebc0, 12:52Z: one volatile pointer slot per cell, four-bit tags)
- kprog/x86/x86_sim_local_bpf.h: differs (commit 5fe600ebc0)

The image therefore does not match HEAD; the results above are for master f5b8771255. The OTel and Tracee runs use an image rebuilt from HEAD (see the sibling directory).
