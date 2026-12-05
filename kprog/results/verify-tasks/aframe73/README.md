# Tracee return-tag preservation

Tracee post-TNNfTY: before 0 accepted / 1 refused; after the recovered load 0 accepted / 1 refused. Application-wide counts were not refreshed; other applications were not regenerated or loaded. B generated at e73e95a808 was loaded once on Spark1 and refused at B27343 after 2,942 processed instructions. verify source commit is c65d03ba6587a59916d4e33853e8757c12664b10. The shared verdict index records key 16a17f7da24204e2fd81d678030687992a0108c8c21c024189a9aad073e9d08d.

B42 writes 0xbbbbbbba to the packed tag storage at fp-28. The next recorded access to these bytes on the refusing path is B26454, a halfword read whose interval becomes 0..65535. The entry return tag in that cell consequently admits zero at the native restore; B27343 reaches the existing return rejection. return-tag-fullword-cause.json records both accesses. This establishes a lost static interval rather than a runtime tag overwrite.

c1b230becd accesses packed tags through complete 64-bit may_alias words, permits forwarding, and keeps the same storage size and all tag updates. The actual header macros pass 717,926,400 comparisons with unpacked tags. Its own production delta is 4 additions / 5 deletions plus one freeze row; the complete candidate chain has 103 additions / 67 deletions plus fourteen freeze rows. The design sentence is the faithful ISA interpreter specialized to P, analyzed by ordinary abstract interpretation (kprog/docs/design.md). The checker and existing semantic refusal logic retain their definitions.

Candidate commits are 8522ed6286, 63fd353563, 549508a20f, 9adf16177e, bd317db23c, e73e95a808 and c1b230becd. They remain in /var/tmp/kprog-worktrees/kprog-aframe73; no production change landed. Raw artifacts are /workspaces/kprog-raw/aframe73/.
