from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe165');OLD=Path('/workspaces/kprog-raw/aframe161')
for n in ('driver.py','server.py','load.py','generate.sh'):
 s=(OLD/n).read_text().replace('aframe161','aframe165').replace('AFRAME161','AFRAME165').replace('20161','20165')
 if n=='driver.py':
  start=s.index("  old=sorted(prior[key]")
  end=s.index("  p=call('vindex.py','claim'",start)
  s=s[:start]+'''  b=d/'trusted_arm64.bpf.o';shape=json.loads((R/'inner'/(key+'.json')).read_text())
  ctx=request_context(rows[key],json.loads((d/'artifacts.json').read_text()),BH,shape)
  assert not any(m['name']=='LINUX_KERNEL_VERSION' and m['name'] not in ctx['globals'] for m in ctx['maps'])
  cp=R/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(ctx,indent=2)+'\\n')
  p=call('bsame.py','--digest',b);assert p.returncode==0,p.stdout+p.stderr
  x.update(B=str(b),context=str(cp),previous_B=None,comparison='no retained B for this request; canonical digest '+p.stdout.strip(),B_sha256=sha(b),verify_b_sha256=BH)
''' +s[end:]
  s=s.replace("subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)","subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)")
  s=s.replace("while True:\n collect();compare();package()", "while True:\n collect();compare();package()")
 if n=='generate.sh':s=s.replace('7200s','6000s')
 (R/n).write_text(s)
 if n.endswith('.py'):compile(s,str(R/n),'exec')
(R/'driver-wrapper.py').write_text("from pathlib import Path\nimport runpy,traceback\ntry:runpy.run_path('/workspaces/kprog-raw/aframe165/driver.py',run_name='__main__')\nexcept BaseException:\n Path('/workspaces/kprog-raw/aframe165/pipeline-error.txt').write_text(traceback.format_exc());raise\n")
print('prepared two-worker generation and first-load collection; port 20165')
