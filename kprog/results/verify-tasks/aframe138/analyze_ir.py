#!/usr/bin/env python3
import collections,json,re,subprocess,sys
from pathlib import Path
path,out=sys.argv[1:3]
proc=subprocess.Popen(['/usr/bin/opt-18','-passes=function(simplifycfg)','-S',path,'-o','-'],stdout=subprocess.PIPE,text=True)
functions=[]; current=None; metadata={}; decls={}
for line in proc.stdout:
 if line.startswith('define '):
  current=dict(name=re.search(r'@([^ (]+)',line).group(1),instructions=0,blocks=0,allocas={},types=collections.Counter()); functions.append(current)
 elif line.startswith('}'):
  current=None
 elif current is not None:
  if re.match(r'^[^ ;].*:',line): current['blocks']+=1
  if line.startswith('  ') and not line.lstrip().startswith(';'): current['instructions']+=1
  m=re.match(r'  (%[^ ]+) = alloca (.*?), align ',line)
  if m: current['allocas'][m[1]]=dict(type=m[2],uses=0); current['types'][m[2]]+=1
  elif line.startswith('  '):
   for v in re.findall(r'%[-a-zA-Z$._0-9]+',line):
    if v in current['allocas']: current['allocas'][v]['uses']+=1
  m=re.search(r'@llvm.dbg.declare\(metadata ptr (%[^,]+), metadata !(\d+)',line)
  if m: decls[(current['name'],m[1])]=m[2]
 elif line.startswith('!') and '!DILocalVariable(' in line:
  m=re.match(r'!(\d+) = .*?name: "([^"]*)"',line)
  if m: metadata[m[1]]=m[2]
rc=proc.wait()
if rc: raise SystemExit(rc)
for f in functions:
 names=collections.Counter(metadata.get(decls.get((f['name'],v)),a['type']) for v,a in f['allocas'].items())
 f['alloca_count']=len(f['allocas']);f['alloca_names']=names.most_common(30);f['types']=f['types'].most_common(20)
 f['highest_use_allocas']=[dict(value=v,**a,name=metadata.get(decls.get((f['name'],v)))) for v,a in sorted(f['allocas'].items(),key=lambda kv:-kv[1]['uses'])[:20]]
 del f['allocas']
Path(out).write_text(json.dumps(dict(input=path,functions=functions),indent=2)+'\n')
print(json.dumps([dict(name=f['name'],instructions=f['instructions'],blocks=f['blocks'],allocas=f['alloca_count'],top_names=f['alloca_names'][:5]) for f in functions]))
