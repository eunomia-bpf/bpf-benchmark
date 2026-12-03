from pathlib import Path
src=Path('/workspaces/repository/kprog/formal/.lake/build/lib/lean')
dst=Path('/var/tmp/kprog-worktrees/kprog-formal28/kprog/formal/.lake/build/lib/lean')
n=0
for p in src.rglob('*'):
 if p.is_file():
  q=dst/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True)
  if not q.exists(): q.symlink_to(p);n+=1
print('artifact links',n)
