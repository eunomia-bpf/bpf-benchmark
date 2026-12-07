import pathlib,subprocess,re,json,posixpath,sys
repo=pathlib.Path('/workspaces/repository'); formal=repo/'kprog/formal'; raw=pathlib.Path('/workspaces/kprog-raw/formal269'); scratch=pathlib.Path('/var/tmp/kprog-tmp/formal269')
base=json.loads((raw/'export-command.json').read_text())
revs=sys.argv[1:];rows=[]
for rev in revs:
 commit=subprocess.check_output(['git','rev-parse',rev],cwd=repo,text=True).strip()
 tracked=set(subprocess.check_output(['git','ls-tree','-r','--name-only',commit,'kprog','kinsn/module/include'],cwd=repo,text=True).splitlines()); cache={}
 def blob(name):
  if name not in cache: cache[name]=subprocess.check_output(['git','show',commit+':'+name],cwd=repo,text=True)
  return cache[name]
 def expand(text,name,stack=()):
  out=['#line 1 "'+str(repo/name)+'"\n']
  for lineno,line in enumerate(text.splitlines(True),1):
   m=re.match(r'\s*#\s*include\s*"([^"]+)"',line)
   if m:
    inc=m.group(1); target=posixpath.normpath(posixpath.join(posixpath.dirname(name),inc)) if not inc.startswith('/') else posixpath.relpath(inc,str(repo))
    if target in tracked and target not in stack:
     out.append(expand(blob(target),target,stack+(name,)));out.append('#line '+str(lineno+1)+' "'+str(repo/name)+'"\n');continue
    if not inc.startswith('/'): line='#include "'+str((repo/posixpath.dirname(name)/inc).resolve())+'"\n'
   out.append(line)
  return ''.join(out)
 unit=scratch/'historical-context.c';unit.write_text(expand((formal/'build/x86_context_skb.bpf.c').read_text(),'kprog/formal/build/x86_context_skb.bpf.c'))
 cmd=base[:];cmd[cmd.index('-o')+1]=str(scratch/'X86ContextSkb.lean');cmd[-1]=str(unit)
 log=raw/('export-'+rev.replace('^','-parent')+'.log')
 with log.open('w') as out: p=subprocess.run(cmd,cwd=formal,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
 ls=log.read_text().splitlines();diag=[l for l in ls if 'error' in l.lower() or 'syntax' in l.lower()]
 row={'revision':rev,'commit':commit,'exit_code':p.returncode,'log':str(log),'diagnostics':diag[:3],'historical_headers':len(cache)}; rows.append(row);print(json.dumps(row),flush=True)
 (raw/'history-exports.json').write_text(json.dumps(rows,indent=2)+'\n')
