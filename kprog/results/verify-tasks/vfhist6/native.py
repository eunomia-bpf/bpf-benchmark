from pathlib import Path
import re,json,subprocess,gzip,collections
raw=Path('/workspaces/kprog-raw/vfhist6');s=json.loads((raw/'live-frame.json').read_text());row=(raw/'requests.tsv').read_text().strip().split('\t')
p=subprocess.run(['llvm-objdump-18','--no-show-raw-insn','-d','--disassemble-symbols='+row[3],row[4]],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
with gzip.open(raw/'native-disassembly.log.gz','wt') as f:f.write(p.stdout)
insns={hex(int(m[1],16)):m[2].strip() for m in re.finditer(r'^\s*([0-9a-f]+):\s+(.+)$',p.stdout,re.M)}
for o in s['overflow_objects']:
 for a in o['accesses']:a['native_instruction']=insns.get(a['native_pc'])
 o['native_reads']=dict(collections.Counter(a['native_pc'] for a in o['accesses'] if a['operation']=='read' and a['native_pc']))
 o['native_writes']=dict(collections.Counter(a['native_pc'] for a in o['accesses'] if a['operation']=='write' and a['native_pc']))
 for kind in ['read','write']:
  o['first_'+kind]=next((a for a in o['accesses'] if a['operation']==kind),None)
for point in [s['peak']]+s['deepest_frame_points']:point['native_instruction']=insns.get(point['native_pc'])
(raw/'live-frame.json').write_text(json.dumps(s,indent=2)+'\n')
for o in s['overflow_objects']:
 print(json.dumps(dict(object=o['object'],offset=o['offset'],reads=o['reads'],writes=o['writes'],first_read=o['first_read'],first_write=o['first_write']))[:2000])
