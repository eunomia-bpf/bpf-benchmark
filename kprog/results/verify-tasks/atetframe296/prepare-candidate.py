from pathlib import Path
import json, hashlib, tarfile, io, subprocess, sys, struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe296');G=Path('/workspaces/kprog-raw/atetframe296/gen');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe296')
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T));from vindex import request_context
assert Path('/workspaces/kprog-raw/atetframe296/generate.rc').read_text().strip()=='0'
rows=[s.split('\t') for s in (R/'requests.tsv').read_text().splitlines()]
verify_hash=hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
records=[];pending=[];measurements={}
assert json.loads((R/'frame-evidence.json').read_text())['native_counter_sites'] == 1, 'Expected exactly the named native-copy lowering site'
def call(name,args):
 p=subprocess.run(args,capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (R/name).write_text(p.stdout);(R/(name+'.stderr')).write_text(p.stderr)
 return p
for row in rows:
 key=row[0]+'-'+row[2]
 generation=json.loads((G/key/'gen.json').read_text())
 assert generation['status']=='generated',generation
 with (G/key/'trusted_arm64.bpf.o').open('rb') as f:
  e=ELFFile(f)
  for sec in e.iter_sections():
   if not int(sec['sh_flags'])&4:continue
   accesses=[(n,o) for n,(op,regs,o,imm) in enumerate(struct.iter_unpack('<BBhi',sec.data())) if ((op&7 in (2,3) and regs&15==10) or (op&7==1 and regs>>4==10))]
   measurements.setdefault(key,{})[sec.name]=dict(instructions=sec.data_size//8,deepest_direct_access=min([o for n,o in accesses],default=0),first_beyond_512=next((dict(B=n,offset=o) for n,o in accesses if o < -512),None))
(R/'candidate-frame-measurements.json').write_text(json.dumps(measurements,indent=2)+'\n')
assert all(section['first_beyond_512'] is None for sections in measurements.values() for section in sections.values()), measurements
# Keep the measured frame next to the standard checker verdict.
for row in rows:
 key=row[0]+'-'+row[2];post=row[2];g=G/key;obj=g/'trusted_arm64.bpf.o'
 old=Path('/workspaces/kprog-raw/atetframe291/gen/'+key+'/trusted_arm64.bpf.o')
 ctx=request_context(row,json.loads((g/'artifacts.json').read_text()),verify_hash,json.loads((Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json')).read_text()))
 cp=R/(post+'.context.json');cp.write_text(json.dumps(ctx,indent=2)+'\n')
 comp=call(post+'.bsame.txt',['python3',str(T/'bsame.py'),str(old),str(obj)])
 assert comp.returncode in (0,1),comp.stderr
 claim=call(post+'.claim.json',['python3',str(T/'vindex.py'),'lookup' if comp.stdout.startswith('same') else 'claim',str(obj),str(cp),* ([] if comp.stdout.startswith('same') else ['atetframe296'])])
 (R/(post+'.claim.rc')).write_text(str(claim.returncode)+'\n')
 assert claim.returncode in (0,1,3),claim.stderr
 record=dict(key=key,post=post,comparison=comp.stdout.strip(),claim_exit=claim.returncode,source_commit=json.loads((g/'gen.json').read_text())['source_commit'],verify_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','HEAD','--','kprog/verify'],stdin=subprocess.DEVNULL,text=True).strip())
 if claim.returncode==0:record['retained']=json.loads(claim.stdout)
 elif claim.returncode==1:
  assert not comp.stdout.startswith('same'),'Same B has no indexed context; investigate instead of loading'
  pending.append(row)
 records.append(record)
 with obj.open('rb') as f:
  e=ELFFile(f);sections={}
  for sec in e.iter_sections():
   if not int(sec['sh_flags'])&4:continue
   accesses=[(n,o) for n,(op,regs,o,imm) in enumerate(struct.iter_unpack('<BBhi',sec.data())) if ((op&7 in (2,3) and regs&15==10) or (op&7==1 and regs>>4==10))]
   sections[sec.name]=dict(instructions=sec.data_size//8,deepest_direct_access=min([o for n,o in accesses],default=0),first_beyond_512=next((dict(B=n,offset=o) for n,o in accesses if o < -512),None))
  measurements[key]=sections
(R/'candidate-comparisons.json').write_text(json.dumps(records,indent=2)+'\n');(R/'candidate-frame-measurements.json').write_text(json.dumps(measurements,indent=2)+'\n')
if not pending:
 print('No reserved loads; inspect candidate-comparisons.json');raise SystemExit(0)
phase='atetframe296-001';files={}
def add(p,name=None):
 p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
for row in pending:
 key=row[0]+'-'+row[2];g=G/key
 for n in ['gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o']:add(g/n)
 for p in row[4:6]:add(p)
 add(Path('/workspaces/kprog-raw/verify-arm64-20261202/inner')/(key+'.json'))
req=R/(phase+'.tsv');req.write_text(''.join('\t'.join(row)+'\n' for row in pending));add(req)
add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
ident=dict(phase=phase,keys=[r[0]+'-'+r[2] for r in pending],files={n:hashlib.sha256(d).hexdigest() for n,(d,m) in files.items()},records=records)
ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
with tarfile.open(R/(phase+'-input.tar.gz'),'w:gz') as t:
 for name,(data,mode) in files.items():
  m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
(R/'jobs.json').write_text(json.dumps([dict(phase=phase,keys=ident['keys'],host=1)]));(R/'schedule.done').write_text('complete\n')
with (R/'load-server.log').open('xb') as log:
 p=subprocess.Popen(['setsid','nohup','python3',str(R/'load-server.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
(R/'load-server.pid').write_text(str(p.pid)+'\n')
relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/atetframe296-1.sh')
assert not relay.exists()
relay.write_text('''# host: spark1
set -e
r=/home/yunwei37/kprog-verify/atetframe296
mkdir -p "$r"
curl -fsS http://10.42.1.20:57296/load.py -o "$r/load.py" < /dev/null
setsid nohup python3 "$r/load.py" 1 > "$r/worker.log" 2>&1 < /dev/null &
echo $! > "$r/worker.pid"
cat "$r/worker.pid" < /dev/null
''')
print('Comparison complete; reserved',len(pending),'first loads; server',p.pid)
