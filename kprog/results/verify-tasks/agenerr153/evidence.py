from pathlib import Path
import gzip,json,re,subprocess
R=Path('/workspaces/kprog-raw/agenerr152'); O=Path('/workspaces/kprog-raw/agenerr153')
records=json.loads((R/'records.json').read_text())
assert len(records)==1
key,x=next(iter(records.items()))
assert x['status'] in ('accepted','refused')
p=Path(x['log']);text=(gzip.open(p,'rt',errors='replace') if p.suffix=='.gz' else p.open(errors='replace')).read()
m=re.search(r'processed (\d+) insns',text);s=re.search(r'stack depth ([0-9+ ]+)',text)
e=dict(request=key,source_commit=x['source_commit'],verify_commit=x['verify_commit'],verdict=x['status'],log=str(p),processed=int(m[1]) if m else None,stack=s[1].strip() if s else None)
summary=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(p)],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL).stdout
(O/'vlog.txt').write_text(summary)
at=re.search(r'\tB(\d+)\t',summary)
if at:
 b=int(at[1]);e['B_instruction']=b
 address=subprocess.run(['llvm-addr2line-18','-e',x['B'],hex(8*b)],capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL).stdout.strip()
 e['generated_location']=address
 line=re.search(r':(\d+)(?::\d+)?$',address)
 source=Path('/var/tmp/kprog-tmp/agenerr152/candidate.c')
 if line and source.exists():
  n=int(line[1]);lines=source.read_text().splitlines();e['generated_C_line']=n
  for i in range(min(n,len(lines))-1,max(0,n-120),-1):
   match=re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/',lines[i])
   if match:
    e['native_P']=match[1];e['native_instruction']=match[2];break
  (O/'source-location.txt').write_text('\n'.join(f'{i+1}: {lines[i]}' for i in range(max(0,n-5),min(len(lines),n+3)))+'\n')
 e['refusal']=summary.strip().split('\t')[3]
(O/'instruction-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
print(summary.strip())
print(json.dumps({k:v for k,v in e.items() if k not in ('log','verify_commit')}))
