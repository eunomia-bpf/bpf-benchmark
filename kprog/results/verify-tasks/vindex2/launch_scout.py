import collections,json,re,shlex
from pathlib import Path
D=Path('/workspaces/kprog-raw/vindex2');U=json.loads((D/'all-unmatched.json').read_text());ds=set()
for r in U:
 p=Path(r['log']).parent
 for d in (p.parent,p.parent.parent):
  if str(d).startswith('/workspaces/kprog-raw/'):ds.add(d)
def expand(s,env):
 return re.sub(r'\$(?:\{([A-Za-z_][A-Za-z_0-9]*)\}|([A-Za-z_][A-Za-z_0-9]*))',lambda m:env.get(m[1] or m[2],m[0]),s)
plans=[];errors=[]
for directory in sorted(ds):
 for script in directory.glob('*.sh'):
  if script.stat().st_size>100000:continue
  text=script.read_text(errors='replace');env={};binary_files=[];wrapper_inner=''
  for line in text.splitlines():
   try:tokens=shlex.split(line,comments=True)
   except ValueError:continue
   # Only static assignments, never evaluate shell or Python code.
   for token in tokens:
    m=re.fullmatch(r'([A-Za-z_][A-Za-z_0-9]*)=(.*)',token)
    if m and not any(x in m[2] for x in ('$(','`')):
     value=expand(m[2],env)
     if '$' not in value:env[m[1]]=value
    else:break
   if 'sha256sum' in tokens and any('verify-b' in t for t in tokens):
    m=re.search(r'>>?\s*([^&].*?)(?:\s*;|$)',line)
    if m:
     try:target=expand(shlex.split(m[1])[0],env)
     except (ValueError,IndexError):continue
     if target.startswith('/') and '$' not in target and Path(target).is_file():binary_files.append(target)
   # Recognize the exact three-argument wrapper used by retained control runs.
   if 'run_guest.sh' in line and 'REQ="$1"' in line and '"$2" "$3"' in line:
    m=re.search(r'INNER=([^ ]+)',line)
    if m:wrapper_inner=expand(m[1].strip('"'),env)
   expanded=[expand(t,env) for t in tokens]
   cli=next((i for i,t in enumerate(expanded) if t.endswith('/run_guest.sh')),None)
   if cli is not None and len(expanded)>cli+3:
    gen,out=expanded[cli+2:cli+4];req=next((t[4:] for t in expanded[:cli] if t.startswith('REQ=')),None);inner=next((t[6:] for t in expanded[:cli] if t.startswith('INNER=')),None)
   elif expanded and expanded[0]=='run' and wrapper_inner and len(expanded)>=4:
    req,gen,out=expanded[1:4];inner=wrapper_inner
   else:continue
   if not all(isinstance(x,str) and x.startswith('/workspaces/') and '$' not in x for x in (req,gen,out,inner)):continue
   plans.append(dict(script=str(script),line=line,request_file=req,gen=gen,out=out,inner=inner,binary_files=list(binary_files)))
(D/'launch-plans.json').write_text(json.dumps(plans,indent=2)+'\n')
print('plans',len(plans),'binary evidence',sum(bool(p['binary_files']) for p in plans))
for p in plans:
 if p['binary_files']:print(p['script'],p['out'],p['binary_files'])
