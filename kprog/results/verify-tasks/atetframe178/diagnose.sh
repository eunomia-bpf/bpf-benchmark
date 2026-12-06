#!/bin/bash
R=/workspaces/kprog-raw/atetframe178
S=/var/tmp/kprog-tmp/atetframe178
if [ "$(cat "$R/generate.rc")" = 0 ]; then
  /usr/bin/llc-18 -O2 -march=bpf -mcpu=v4 -bpf-stack-size=4096 -non-global-value-max-name-size=4294967295 -basic-block-sections=labels -start-before=prologepilog -stop-after=prologepilog "$S/generate-selected/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/generated/trusted_arm64.bpf.ordered.mir" -o "$S/layout.mir" > "$R/layout.log" 2>&1 < /dev/null
  rc=$?; echo "$rc" > "$R/layout.rc"
  if [ "$rc" = 0 ]; then python3 "$R/layout.py" > "$R/layout-summary.log" 2>&1 < /dev/null; echo "$?" > "$R/layout-summary.rc"; fi
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop atetframe178 > "$R/drop.log" 2>&1 < /dev/null
echo "$?" > "$R/drop.rc"
