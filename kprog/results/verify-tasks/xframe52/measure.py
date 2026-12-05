from pathlib import Path
import subprocess,re,json
R=Path('/workspaces/kprog-raw/xframe52')
rows=[]
for old in sorted(Path('/workspaces/kprog-raw/xframe50/gen').glob('*/trusted_x86.bpf.o')):
 new=R/'gen'/old.parent.name/old.name
 def frame(obj):
  s=subprocess.check_output(['llvm-objdump-18','-d',str(obj)],text=True)
  return max([int(v,0) for v in re.findall(r'r10 - (0x[\da-f]+|\d+)',s)]+[0])
 row=dict(request=old.parent.name,old_object=str(old),old_frame_bytes=frame(old))
 if new.exists():
  same=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(new)],capture_output=True,text=True)
  row.update(object=str(new),frame_bytes=frame(new),comparison=same.stdout.strip(),comparison_exit=same.returncode)
 rows.append(row)
(R/'measurements.json').write_text(json.dumps(rows,indent=2)+'\n')
for row in rows:print(row['request'],row['old_frame_bytes'],row.get('frame_bytes','pending'),row.get('comparison','pending'))
