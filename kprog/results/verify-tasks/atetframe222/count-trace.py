from pathlib import Path
from collections import Counter,defaultdict
import os,select,time,gzip,re,json
R=Path('/workspaces/kprog-raw/atetframe222/diagnostic');R.mkdir(exist_ok=True)
fd=os.open('/sys/kernel/tracing/trace_pipe',os.O_RDONLY|os.O_NONBLOCK)
counts=defaultdict(Counter);pattern=re.compile(rb'insn=(-?\d+) caller=(?:0x)?([0-9a-fA-F]+)');pending=b'';lost=0;lines=0;last=time.monotonic()
(R/'counter.ready').write_text('ready\n')
with gzip.open(R/'instruction-trace.txt.gz','wb',compresslevel=1) as raw:
 while True:
  ready=select.select([fd],[],[],0.2)[0]
  if ready:
   try:data=os.read(fd,1048576)
   except BlockingIOError:continue
   if data:
    last=time.monotonic();raw.write(data);pending+=data;parts=pending.split(b'\n');pending=parts.pop()
    for line in parts:
     lines+=1
     if b'LOST' in line:lost+=1
     m=pattern.search(line)
     if m:counts[int(m[2],16)][int(m[1])]+=1
  if (R/'counter.stop').exists() and time.monotonic()-last>1:break
os.close(fd)
out=dict(source='trace_pipe',lost_event_markers=lost,lines=lines,trailing_bytes=len(pending),callers={str(c):{str(n):v for n,v in ns.items()} for c,ns in counts.items()})
(R/'trace-counts.json').write_text(json.dumps(out)+'\n')
(R/'counter.done').write_text('complete\n')
