from pathlib import Path
import json,subprocess,sys
r=Path('/workspaces/kprog-raw/agenerr149');c=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
assert (r/'generate3.done').read_text().strip()=='0'
from elftools.elf.elffile import ELFFile
import struct
frames={}
for obj in (r/'candidate3').glob('*/trusted_arm64.bpf.o'):
 with obj.open('rb') as handle:
  elf=ELFFile(handle)
  for section in elf.iter_sections():
   if not section['sh_flags'] & 4:continue
   depth=0
   data=section.data()
   for i in range(0,len(data),8):
    op,regs,off,imm=struct.unpack_from('<BBhi',data,i)
    if off<0 and ((op&7==1 and regs>>4==10) or (op&7 in (2,3) and regs&15==10)):
     depth=max(depth,-off)
   frames[section.name]=depth
(r/'static-frame.json').write_text(json.dumps(dict(section_frame_bytes=frames,method='Direct R10-relative BPF memory offsets'),indent=2)+'\n')
assert sum((n+31)//32*32 for n in frames.values())<=512,frames
subprocess.run(['python3',str(r/'driver.py')],stdin=subprocess.DEVNULL,check=True)
(r/'schedule.done').write_text('comparison, claim and packaging complete\n')
jobs=json.loads((r/'jobs.json').read_text())
if jobs:
    port=(r/'port.txt').read_text().strip()
    address=subprocess.check_output(['hostname','-I'],stdin=subprocess.DEVNULL).decode().split()[0]
    request=c/'spark-relay/req/agenerr149-1.sh'
    assert not request.exists()
    temporary=request.with_suffix('.tmp')
    temporary.write_text('# host: spark1\nset -eu\nD=/home/yunwei37/kprog-verify/agenerr149\nmkdir -p "$D"\ncurl --fail --silent --show-error http://'+address+':'+port+'/load.py -o "$D/load.py" < /dev/null\nsetsid nohup python3 "$D/load.py" 1 > "$D/run.log" 2>&1 < /dev/null &\necho LOAD_DRIVER_PID:$!\n')
    temporary.replace(request)
    print('queued agenerr149-1.sh',flush=True)
else:print('No first load needed',flush=True)
(r/'dispatch.done').write_text('complete\n')
