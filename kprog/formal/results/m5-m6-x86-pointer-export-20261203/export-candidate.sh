#!/bin/bash
W=/var/tmp/kprog-worktrees/kprog-formal72
R=/workspaces/kprog-raw/formal72
cd "$W/kprog/formal" || exit 2
mkdir -p build
sed "s@/workspaces/repository/kprog/x86/x86_sim_inline.h@$W/kprog/x86/x86_sim_inline.h@" c/x86_context_skb.bpf.c > build/x86_context_skb.bpf.c
/workspaces/repository/kprog/formal/external/clean/clightgen -lean -normalize -fstruct-passing -DKPROG_X86_PROGRAM_EXPORT=1 -include c/ProgramSections.h -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src -o build/X86ContextSkb.lean build/x86_context_skb.bpf.c > "$R/export-candidate.log" 2>&1
rc=$?; echo $rc > "$R/export-candidate.exit"
