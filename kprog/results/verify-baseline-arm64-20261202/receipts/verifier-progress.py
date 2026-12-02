from pathlib import Path
import datetime,json,os,struct,sys
V=Path('/workspaces/kprog-raw/verify-arm64-20261202')
PIDS=[67030,71412,71531,71911]
scan='--scan' in sys.argv
candidates={} if scan else json.loads((V/'arm64-progress-candidates.json').read_text())
records=[]
for pid in PIDS:
 try:
  maps=[]
  for line in Path(f'/proc/{pid}/maps').read_text().splitlines():
   fields=line.split();start,end=[int(x,16) for x in fields[0].split('-')]
   if end-start==2**31 and fields[1]=='rw-p' and len(fields)==5:maps.append((start,end))
  assert len(maps)==1,(pid,maps)
  base,end=maps[0]
  fd=os.open(f'/proc/{pid}/mem',os.O_RDONLY)
  if scan:
   offsets=set();chunk=8*1024*1024;patterns=[struct.pack('<II',5,16*1024*1024+slack) for slack in [0,4096]]
   for pos in range(base,end,chunk):
    data=os.pread(fd,min(chunk+8,end-pos),pos)
    for pattern in patterns:
     hit=data.find(pattern)
     while hit!=-1:
      env=pos+hit-2200
      if env>=base and env%8==0:offsets.add(env-base)
      hit=data.find(pattern,hit+1)
   candidates[str(pid)]=sorted(offsets)
  for off in candidates.get(str(pid),[]):
   head=os.pread(fd,64,base+off);idx,prev,prog,ops=struct.unpack_from('<IIQQ',head)
   processed,jumps=struct.unpack('<II',os.pread(fd,12,base+off+25756)[::1][:4]+os.pread(fd,4,base+off+25764))
   log=struct.unpack('<QQQIII',os.pread(fd,36,base+off+2176))
   if prog<0xffff000000000000 or ops<0xffff800000000000 or idx>1000000 or processed>16777217 or log[3]!=5:continue
   records.append(dict(pid=pid,env_offset=off,insn_idx=idx,processed=processed,jumps=jumps,log_end=log[1],log_max=log[5]))
  os.close(fd)
 except FileNotFoundError:pass
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
if scan:(V/'arm64-progress-candidates.json').write_text(json.dumps(candidates))
with (V/'arm64-verifier-progress.jsonl').open('a') as f:f.write(json.dumps(dict(utc=stamp,scan=scan,records=records))+'\n')
print(json.dumps(dict(utc=stamp,scan=scan,candidates={pid:len(v) for pid,v in candidates.items()},records=records)),flush=True)
