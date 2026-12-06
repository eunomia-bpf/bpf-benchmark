from pathlib import Path
import re,collections,json
r=Path('/workspaces/kprog-raw/aframe261');t=Path('/var/tmp/kprog-tmp/aframe261');source=(t/'source.c').read_text().splitlines();pc={};op={};cur='entry';kind='entry'
for n,line in enumerate(source,1):
 m=re.search(r'/\* (0x[0-9a-f]+): (\w+)',line)
 if m:cur,kind=m.groups()
 pc[n]=cur;op[n]=kind
by=collections.Counter();byop=collections.Counter();ns=collections.Counter();ln=0;active=False;total=0;semis=0;releases=0
p=t/'expanded.i'
for line in p.open():
 total+=len(line);semis+=line.count(';');releases+=line.count('__a64_release_old')
 m=re.match(r'# (\d+) "([^\"]+)"',line)
 if m:ln=int(m[1]);active=m[2].endswith('trusted_arm64.bpf.c');continue
 if active:by[pc.get(ln,'?')]+=len(line);byop[op.get(ln,'?')]+=len(line);ns[pc.get(ln,'?')]+=line.count(';')
 ln+=1
out=dict(source_lines=len(source),source_bytes=(t/'source.c').stat().st_size,expanded_bytes=p.stat().st_size,semicolons=semis,release_identifiers=releases,specialized_direct_instructions=sum('#define ARM64_SIM_L_STACK_RELEASE(OLD) do' in x for x in source),by_opcode=byop.most_common(10),largest_instructions=[dict(pc=p,bytes=z,semicolons=ns[p]) for p,z in by.most_common(8)])
(r/'writer-expansion.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['by_opcode','largest_instructions']}))
