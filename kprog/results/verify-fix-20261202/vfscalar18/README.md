# Context outcome and filter-argument retry

context/ records the inherited candidate's single stock-checker load from
/workspaces/kprog-raw/verify-fix-scalar16-context-20261202. Its first refusal
is policy_stats range access at B7384: value_size=80, maximum offset=2040.
The native SETE/MOVZX argument is 0 or 1, and its XOR-9 counter index is 8 or 9.
native-range.txt and range-notes.txt bind those native instructions to this B
refusal. Acceptance of the context-helper path remains open. The inherited
candidate was restored before its window ended.

filter-argument/ records two newly generated B programs from
/workspaces/kprog-raw/verify-fix-scalar18-20261202. The candidate combines
vfsmall17's scalar-cell/lifetime representation with full-width PUSH/POP
representatives. Each B was loaded once through kprog/verify with recorded map
shapes. generic_retkprobe_filter_arg stops at B4, stack write -528 size 8;
generic_kprobe_filter_arg stops at B3, stack write -520 size 8. programs.json
records object identities, source and verification-tool commits, generation
results and maximum direct stack offsets. Both full checker logs are retained.
The window restored all five source paths and rebuilt packet-bounds before
releasing the lock. The affected refusals ended this trial before application
and corpus checks.

The vfsmall17 six-program trial remains recorded in its own receipt: five
programs first stop at B frame writes, while cgroup_bpf_run_filter_skb reaches
its native scalar-address read. Its scalar storage scheme is the basis of this
filter-argument retry. The 14 process_event requests keep the native-task-read
classification recorded by vfscalar16 and vfscalar17.

counts.tsv retains vfsmall13's full 388-program census, 95 accepted, in both
columns after these restored trials. This task adds no full-corpus measurement
or production change. The next compiler steps are preserving the SETE boolean
range and reducing the filter-argument B frames while retaining pointer cells.
