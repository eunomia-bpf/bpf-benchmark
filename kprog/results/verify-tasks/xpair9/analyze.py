import gzip,json,re,subprocess
from pathlib import Path
R=Path('/workspaces/kprog-raw/xpair9');W=Path('/var/tmp/kprog-worktrees/kprog-xpair9')
d=json.loads((R/'decisions.json').read_text())[0]
if d['status']!='refused':print(d['status']);raise SystemExit
log=gzip.open(d['log'],'rt').read();v=d['vlog'].split('\t');at=int(v[2][1:]);lines=log.splitlines();end=max(n for n,l in enumerate(lines) if l.startswith(f'{at}: ('))
obj=d['object'];asm=subprocess.check_output(['llvm-objdump-18','-dl',obj],text=True,stdin=subprocess.DEVNULL).splitlines();m=next(n for n,l in enumerate(asm) if re.match(r'\s*'+str(at)+r':\s',l))
source=None
for line in reversed(asm[:m]):
 z=re.search(r'(/\S+/trusted_x86\.bpf\.c):(\d+)',line)
 if z:source=(z[1],int(z[2]));break
result={'request':d['request'],'candidate_commit':json.loads((R/'verification-identity.json').read_text())['candidate_commit'],'b_index':at,'processed':int(re.search(r'processed (\d+) insns',log)[1]),'checker_context':lines[max(0,end-12):end+8],'mapping':asm[max(0,m-12):m+8]}
if source:
 p,n=source; p=next(Path('/var/tmp/kprog-tmp/xpair9').glob('*/generated/trusted_x86.bpf.c'));c=p.read_text().splitlines();result['source_line']=n;result['generated_context']=c[max(0,n-10):n+5]
 result['native_label']=next((s.strip().rstrip(':') for s in reversed(c[:n]) if re.match(r'x86_l_[0-9a-f]+:',s)),None)
result['native_record_reached']=result.get('native_label')=='x86_l_2190'
(R/'instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
print('verdict refused; processed',result['processed'],'first refusal B'+str(at),'native',result.get('native_label'),'native record P0x2190',result['native_record_reached'])
