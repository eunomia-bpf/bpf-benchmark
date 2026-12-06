from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe161'); OLD=Path('/workspaces/kprog-raw/aregen2')
for n in ('driver.py','server.py','load.py'):
 s=(OLD/n).read_text().replace('aregen2','aframe161').replace('AREGEN','AFRAME161').replace('19405','20161').replace('10.42.1.20','10.42.1.21')
 if n=='driver.py':
  s=s.replace('kprog-aregen\'','kprog-aframe161\'')
  s=s.replace("log=out/(key+'.log.gz')", "log=out/(key+'.log.gz')\n   summary=call('vlog.py',log);(out/(key+'.vlog.txt')).write_text(summary.stdout+summary.stderr)")
  s=s.replace("if not gfile.exists():continue", "if not gfile.exists():\n   if (R/'generate.rc').exists():rec[key]=dict(request=key,app=rows[key][1],status='generation-incomplete',mode='generation-ended-without-product');save()\n   continue")
  s=s.replace("p=call('vindex.py','claim',b,cp,'aframe161');x['claim_rc']=p.returncode;x['claim']=p.stdout.strip()", "if x['comparison'].startswith('same '):\n   x.update(status=old['verdict'],log=old['log'],mode='same-retained-B');rec[key]=x;save();continue\n  p=call('vindex.py','claim',b,cp,'aframe161');x['claim_rc']=p.returncode;x['claim']=p.stdout.strip()")
  s=s.replace("if key in rec and rec[key]['status']!='claim-busy':continue", "if key in rec:continue")
  s=s.replace("for start in range(0,len(pending),8):", "for start in range(0,len(pending),4):").replace("keys=pending[start:start+8]", "keys=pending[start:start+4]")
  s=s.replace("all(x['status'] not in ('claim-busy','claimed-for-first-load') for x in rec.values())", "all(x['status']!='claimed-for-first-load' for x in rec.values())")
  s=s.replace("time.sleep(15)", "if (R/'generate.rc').exists() and not (R/'worktree-removed.txt').exists():\n  p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','aframe161'],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'worktree-removal.log').write_text(p.stdout+p.stderr);p.check_returncode();(R/'worktree-removed.txt').write_text('removed after generation and packaging\\n')\n time.sleep(15)")
  # Cleanup also when the final iteration exits directly.
  s += "\nif not (R/'worktree-removed.txt').exists():\n p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','aframe161'],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'worktree-removal.log').write_text(p.stdout+p.stderr);p.check_returncode();(R/'worktree-removed.txt').write_text('removed after generation and packaging\\n')\nsubprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL,check=True)\n"
 if n=='load.py':
  s=s.replace("'-m','4G'", "'-m','16G'")
  s=s.replace("'/gen '+out+' 2 ", "'/gen '+out+' 1 ")
 (R/n).write_text(s)
for n in ('driver.py','server.py','load.py'):compile((R/n).read_text(),str(R/n),'exec')
print('prepared generation comparison, first-load dispatch, and collection scripts')
