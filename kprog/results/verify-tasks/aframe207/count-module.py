from pathlib import Path
import re,subprocess,json,collections,time,resource
raw=Path('/workspaces/kprog-raw/aframe207')
p=next(Path('/var/tmp/kprog-tmp/aframe207/gen').glob('*/cache/.build-*/generated/*.unoptimized.bc'))
counts=collections.Counter();scopes={};variables=[];functions={};ops=collections.Counter();fn=None;entry='trusted_arm64_arm64_sim_xdp'
start=time.monotonic()
with (raw/'module-count.log').open('w') as log:
 proc=subprocess.Popen(['llvm-dis-18',str(p),'-o','-'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=log,text=True)
 for l in proc.stdout:
  if l.startswith('define '):
   m=re.search(r'@([^ (]+)',l);fn=m.group(1) if m else None
  elif l.startswith('}'):fn=None
  if fn==entry and l.startswith('  '):
   m=re.match(r'  (?:%[^=]+ = )?([a-z]+)',l)
   if m:ops[m[1]]+=1
  m=re.match(r'!([0-9]+) = (?:distinct )?!([A-Za-z]+)[(]',l)
  if not m:continue
  ident=int(m[1]);kind=m[2];counts[kind]+=1
  if kind=='DISubprogram':
   n=re.search('name: "([^"]*)"',l)
   functions[ident]=n[1] if n else '?'
  if kind in ['DILocalVariable','DILexicalBlock','DILexicalBlockFile']:
   s=re.search(r'scope: !([0-9]+)',l)
   if s:scopes[ident]=int(s[1])
  if kind=='DILocalVariable':variables.append(ident)
 rc=proc.wait()
byfunction=collections.Counter()
for ident in variables:
 while ident in scopes:ident=scopes[ident]
 byfunction[functions.get(ident,'?')]+=1
out=dict(module=str(p),returncode=rc,seconds=time.monotonic()-start,peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,debug_metadata=dict(counts),local_variables_by_function=dict(byfunction),entry_instructions=sum(ops.values()),entry_alloca=ops['alloca'],entry_operations=dict(ops))
(raw/'module-count.json').write_text(json.dumps(out,indent=2)+chr(10))
