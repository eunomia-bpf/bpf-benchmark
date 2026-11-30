from pathlib import Path
import ast,hashlib,json,subprocess
r=Path(__file__).parent;f=Path('/workspaces/repository/kprog/formal')
old='cilium-caller-config-byte-result-tag'
def setup(comp,tail,parent,parentjobs,parentpid,parentcontroller,parentdirect,names,obs,note,message):
 new='cilium-caller-config-byte-'+comp;ns='Arm64CiliumCallerConfigByte'+tail;d=f/('results/m5-'+new);p=d/'Proof.lean'
 seal=hashlib.sha256(p.read_bytes()).hexdigest();(r/(new+'-stage1-source.lean')).write_bytes(p.read_bytes());(r/(new+'-plan.json')).write_text(json.dumps({'sources':{ns:{'path':str(p.relative_to(f)),'sha256':seal}},'checks':{'direct':new+'-stage1'}},indent=2)+'\n')
 def transform(s):
  return s.replace(old,'OWNLABEL').replace('config-byte-result-tag','OWNCOMP').replace('Arm64CiliumCallerConfigByteResultTag','OWNNS').replace('config-byte-tag-prefix','config-byte-'+parent).replace('1848',str(parentjobs)).replace('1849',str(parentjobs+1)).replace('OWNLABEL',new).replace('OWNCOMP','config-byte-'+comp).replace('OWNNS',ns)
 for kind in ['publish','audit']:
  s=transform((r/(kind+'-'+old+'-local.py')).read_text());ast.parse(s);(r/(kind+'-'+new+'-local.py')).write_text(s)
 for a,b in [('cleanup-config-byte-result-tag-index.py','cleanup-config-byte-'+comp+'-index.py'),('collect-config-byte-result-tag-local.py','collect-config-byte-'+comp+'-local.py')]:
  s=transform((r/a).read_text());ast.parse(s);(r/b).write_text(s)
 s=transform((r/('finish-'+old+'-local.py')).read_text())
 s=s.replace("['source','execute','value','frame']",repr(names)).replace("axioms')==4",f"axioms')=={len(names)}").replace('4 public queries',str(len(names))+' public queries')
 a=s.index('\nobs=');b=s.index('\nv={',a);s=s[:a]+'\nobs='+repr(obs)+'\n'+s[b:]
 s=s.replace("'scope':'actual original metadata tag read to scalar load tag and writer continuation'","'scope':"+repr(obs.split('.')[0]))
 a=s.index('\nnote=');b=s.index(';todo.write_text',a);s=s[:a]+'\nnote='+repr(note)+s[b:]
 s=s.replace('Derive original scalar load tag while preserving live inputs',message);ast.parse(s);(r/('finish-'+new+'-local.py')).write_text(s)
 s=transform((r/('continue-'+old+'-resume1-local.py')).read_text()).replace("label+'-resume1-status.json'","label+'-stage1-status.json'").replace('pid=2891726','pid='+str(parentpid)).replace('config-byte-'+parent+'-stage2-publish1', 'config-byte-'+parent+'-'+parentcontroller).replace("{'direct':'stage2'","{'direct':"+repr(parentdirect))
 ast.parse(s);q=r/('continue-'+new+'-stage1-local.py');assert not q.exists();q.write_text(s)
 s=(r/'advance-config-byte-tag-prefix-local.py').read_text().replace('cilium-caller-config-byte-tag-prefix',new).replace('Arm64CiliumCallerConfigByteTagPrefix',ns).replace("'parent_pid':2889534","'parent_pid':"+str(parentpid));ast.parse(s);(r/('advance-config-byte-'+comp+'-local.py')).write_text(s)
 x=subprocess.Popen(['taskset','-c','20-23','python3',str(q)],stdin=subprocess.DEVNULL,stdout=(r/('continue-'+new+'-stage1-driver.log')).open('xb'),stderr=subprocess.STDOUT,start_new_session=True)
 a={'pid':x.pid,'parent_pid':parentpid,'script':q.name,'script_sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'source_sha256':seal};(r/('continue-'+new+'-stage1-launch.json')).write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a,indent=2));return x.pid
pid=setup('write','Write','writer',1851,2898425,'resume1','stage1',['stores','access','frontier','bound_frame','helper','leave','readback','execute'],
 'Actual W9 scalar/tag0 stores are constructed from current write access, with actual header/table tag reads transported only through the selected word store and original allocation separation. Original preserve logic and scalar call34 plus actual width1 helper59 plus original return2 compose95 source transitions on SAME two stores. Selected fullword/tag readback, all raw other loads, permissions and frontier remain explicit. No providerpurity/frame/heapidentity/writerRun/afterRep/nativeagreement oracle. Full register/native byte event/runtimeworld/CBZ/wholeP/recount remain M5.',
 'CURRENT实际W9word/tag0两store由currentwriteaccess构造，真实header/table读由原allocation分离导；preserve/call34+width1helper59+return2合95步/SAME两stores及readback；无purity-writerRun-afterRep-nativeagreementoracle；fullLake1852/8根查询（formal/results/m5-cilium-caller-config-byte-write）；nativeframes/event/world/CBZ/wholeP-recount继续。',
 'Execute original byte writer on actual selected stores')
setup('frames','Frames','write',1852,pid,'stage1','stage1',['frontier','access','caller','bound_frame','checked_bound','header_frame','header','table_frame','table_slots','other_gpr','gpr9','pointers','checked_vector','vectors','borrowed','sp','flags'],
 'Derive actual W9 scalar byte/tag0 and preserve the other30 GPR observations, all32 vectors, SP, NZCV, headers/tables and all12 borrowed pointees from the SAME actual word/tag stores and original caller allocation separation. Raw failing/undef/pointer loads retained; checked frontier and permissions/caller frame explicit. No supplied afterRep/nativeagreement/providerpurity or global heap identity. Native byte event/runtimeworld/CBZ/wholeP/recount remain M5.',
 'CURRENT SAME实际W9word/tag0两store导selectedscalarbyte/tag0并保other30GPR/all32vectors/SP/NZCV/header/tables/12borrowedpointees及callerframe，保rawload失败undef/pointer/frontier/access；无afterRep-purity-nativeagreementoracle；fullLake1853/17根查询（formal/results/m5-cilium-caller-config-byte-frames）；nativepair/world/CBZ/wholeP-recount继续。',
 'Preserve complete caller resources through scalar byte stores')
