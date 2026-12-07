from pathlib import Path
import datetime,hashlib,json,os,shutil,subprocess,sys
R=Path('/workspaces/kprog-raw/xframe166')
W=Path('/var/tmp/kprog-worktrees/kprog-xframe166')
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T))
from vindex import request_context
report={'task':'xframe166','request':'post-0s9h2j','checker_loads':0,'started':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 (R/'load.json').write_text(json.dumps(report,indent=2)+'\n')
def call(args,log,env=None):
 with (R/log).open('w') as stream:
  return subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,env=env).returncode
try:
 req=R/'pilot.tsv'
 if not (R/'generation.exit').exists() or (R/'generation.exit').read_text().strip()!='0':raise RuntimeError('generation has not completed successfully')
 row=req.read_text().strip('\n').split('\t');key=row[0]+'-'+row[2]
 g=R/'gen'/key;new=g/'trusted_x86.bpf.o'
 generation=json.loads((g/'gen.json').read_text());report['generating_commit']=generation['source_commit'];report['generation']=generation
 old=Path('/workspaces/kprog-raw/xframe163/rdi/gen')/key/'trusted_x86.bpf.o'
 rc=call(['python3',T/'bsame.py',old,new],'bsame.log')
 comparison=(R/'bsame.log').read_text().strip();report.update(comparison=comparison,comparison_exit=rc,old_object=str(old))
 if rc:raise RuntimeError('object comparison failed')
 if comparison.startswith('same'):
  report['status']='retained';report['retained_verdict']='refused';save();sys.exit(0)
 if not comparison.startswith('different:'):raise RuntimeError('unrecognized object comparison')
 from elftools.elf.elffile import ELFFile
 import struct
 functions=[];slots=0
 with new.open('rb') as stream:
  elf=ELFFile(stream);symbols=elf.get_section_by_name('.symtab')
  for section in elf.iter_sections():
   if section['sh_flags']&4:slots+=section['sh_size']//8
  for symbol in symbols.iter_symbols():
   if symbol['st_info']['type']!='STT_FUNC' or not symbol['st_size']:continue
   section=elf.get_section(symbol['st_shndx']);start=symbol['st_value'];code=section.data()[start:start+symbol['st_size']];frame=0
   for opcode,regs,offset,immediate in struct.iter_unpack('<BBhi',code):
    if ((opcode&7)==1 and regs>>4==10) or ((opcode&7) in (2,3) and regs&15==10):frame=max(frame,-offset)
   functions.append(dict(name=symbol.name,section=section.name,frame=frame,slots=len(code)//8))
 chain=sum((f['frame']+31)//32*32 for f in functions)
 report.update(functions=functions,frames=[f['frame'] for f in functions],rounded_chain=chain,instruction_slots=slots)
 (R/'candidate-layout.json').write_text(json.dumps({k:report[k] for k in ('generating_commit','functions','rounded_chain','instruction_slots')},indent=2)+'\n')
 report['within_requested_layout'] = slots<1048576 and chain<=512
 if not report['within_requested_layout']: raise RuntimeError('candidate exceeds requested instruction/frame layout')
 if sum(f['section']=='.text' for f in functions)>1:raise RuntimeError('more than one helper in .text')
 out=R/'verdicts';out.mkdir(exist_ok=False);inner=out/'inner';inner.mkdir()
 shapes=Path('/workspaces/repository/kprog/results/verify-baseline-20261202/inner-shapes')/(key+'.json')
 shutil.copyfile(shapes,inner/shapes.name);report['inner_shapes_source']=str(shapes)
 binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
 context=request_context(row,json.loads((g/'artifacts.json').read_text()),hashlib.sha256(binary.read_bytes()).hexdigest(),json.loads(shapes.read_text()))
 cp=R/'context.json';cp.write_text(json.dumps(context,indent=2)+'\n')
 report['verify_source_commit']=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify/verify_guest.py'],text=True,stdin=subprocess.DEVNULL).strip()
 report['verify_guest_sha256']=hashlib.sha256((W/'kprog/verify/verify_guest.py').read_bytes()).hexdigest()
 rc=call(['python3',T/'vindex.py','claim',new,cp,'xframe166'],'claim.log');report['claim_exit']=rc
 if rc in (0,3):
  report['status']='retained' if rc==0 else 'busy';save();sys.exit(0)
 if rc!=1:raise RuntimeError('claim input/index error')
 report['status']='reserved';save()
 env=dict(os.environ,REQ=str(req),INNER=str(inner),CPUS='16-19',MEM='16G')
 rc=call(['bash',W/'kprog/verify/run_guest.sh','1',g.parent,out],'guest.log',env)
 report['guest_exit']=rc
 rec=json.loads((out/(key+'.json')).read_text());report['load_result']=rec
 if rec['status'] not in ('accepted','refused'):raise RuntimeError('guest ended without a checker verdict; preserve claim')
 report['checker_loads']=1
 rc=call(['python3',T/'vindex.py','add',new,cp,rec['status'],out/(key+'.log.gz'),'xframe166'],'add.log');report['add_exit']=rc
 if rc:raise RuntimeError('index add failed; preserve claim')
 call(['python3',T/'vlog.py',out/(key+'.log.gz')],'verdict-summary.log')
 report['status']=rec['status'];save()
except Exception as exc:
 report['status']='error';report['error']=str(exc);save();raise
finally:
 report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
 print(json.dumps({k:v for k,v in report.items() if k in ('status','checker_loads','claim_exit','error')}),flush=True)

# One permitted processing-limit diagnostic accompanies this B's indexed verdict.
if report.get('status') == 'refused' and 'processed=16777217' in (R/'verdict-summary.log').read_text():
 if hashlib.sha256(Path('/workspaces/repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest() != report['verify_guest_sha256']:
  raise RuntimeError('diagnostic reader differs from the indexed load')
 rc=call(['bash',R/'diagnostic/run.sh'],'diagnostic-launch.log')
 report['diagnostic_exit']=rc;save()
 if (R/'diagnostic/full-state.log.gz').exists():
  for script in ['btf.py','analyze.py','loops.py']:
   rc=call(['python3',R/script],script+'.log')
   if rc:raise RuntimeError('diagnostic analysis failed: '+script)
  call(['python3',R/'measure_branch.py'],'branch-measure.log')
