import json,subprocess,time
from pathlib import Path
src=Path('/var/tmp/kprog-tmp/aframe316/fixtures-final');out=Path('/var/tmp/kprog-tmp/aframe321/fixtures');out.mkdir(exist_ok=True)
result={};start=time.monotonic()
def run(cmd):return subprocess.run(list(map(str,cmd)),stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
try:
 for mode in ('select','phi','dynamic','volatile','mutable','mixed','cycle','caller-dynamic'):
  fixture=src/(mode+'.ll');changed=out/(mode+'.bc');run(['opt-18','-passes=function(instsimplify,sroa,simplifycfg),globaldce',fixture,'-o',changed]);run(['opt-18','-passes=verify',changed,'-disable-output'])
  checks=[]
  for opt in ('-O0','-O2'):
   for variant in (fixture,changed):
    exe=out/(mode+opt+('source' if variant==fixture else 'simplified'));run(['clang-18',opt,variant,src/'main.c','-o',exe]);checks.append(run([exe]).stdout.strip())
  result[mode]=dict(cases=65536,checksums=checks,equal=len(set(checks))==1)
except Exception as e:result['error']=str(e)
Path('/workspaces/kprog-raw/aframe321/native-fixtures.json').write_text(json.dumps(dict(results=result,seconds=time.monotonic()-start),indent=2)+'\n')
print(json.dumps(dict(fixtures=len([x for x in result.values() if isinstance(x,dict)]),all_equal=all(x.get('equal',False) for x in result.values() if isinstance(x,dict)),error=result.get('error'))))
