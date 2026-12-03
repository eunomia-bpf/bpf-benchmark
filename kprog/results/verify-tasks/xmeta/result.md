The destination issue remains open; no production commit landed.
Read README.md, programs.tsv and evidence.json in this directory first.
Raw diagnostic start files:
- /workspaces/kprog-raw/xmeta/GGE-cell0-stores.json
- /workspaces/kprog-raw/xmeta/executed-native-path-xmeta2.json
- /workspaces/kprog-raw/xmeta/GGE-destination-defuse.json
- /workspaces/kprog-raw/xmeta/preserve-cells-v2.patch
Next exact step: create a fresh task worktree and trace post-GGEWu5's
destination tag at P 0x2dc2, 0x2e94 and 0x3128; identify the first executed
all-slot metadata clear before the stack+0 reload at P 0x3174. Keep the
native write and erase facts only for its actual alias interval.
The dropped worktree save path is in worktree-save.txt.
Named Tracee pair: current 0/2, v1 0/2; v2 0/1 loaded.
The additional xargtype destination pair needs request IDs.
