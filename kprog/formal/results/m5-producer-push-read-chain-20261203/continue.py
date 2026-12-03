from pathlib import Path
import hashlib,json,re,subprocess,sys
d=Path(__file__).parent
root=Path('/workspaces/repository/kprog/formal')
lean='/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal11/toolchain/bin/lean'
for row in json.loads((d/'provider-order.json').read_text()):
    module=row['module']; name=module.split('.')[-1]
    source=root/(module.replace('.','/')+'.lean')
    output=Path('/var/tmp/kprog-tmp/formal59/lean')/(module.replace('.','/')+'.olean')
    attempt=0
    while True:
        label=name+('-current' if attempt==0 else '-migrated'+str(attempt))
        receipt=d/'logs'/(label+'.json'); log=d/'logs'/(label+'.log')
        if not receipt.exists():
            if output.is_symlink():output.unlink()
            rc=subprocess.run([sys.executable,str(d/'run.py'),label,lean,'-j2','-o',str(output),str(source.relative_to(root))],stdin=subprocess.DEVNULL).returncode
            if not receipt.exists():sys.exit(rc or 1)
        data=json.loads(receipt.read_text())
        if data['exit']==0:
            print('PASS '+name+' '+label,flush=True);break
        text=source.read_text(); before=hashlib.sha256(source.read_bytes()).hexdigest()
        if data['source_hashes'].get(str(source.relative_to(root)))!=before:
            raise RuntimeError('source changed since failed compile: '+name)
        changes=[];lines=text.splitlines(True)
        for number in sorted(set(map(int,re.findall(r'\.lean:(\d+):\d+: error\(lean.dependsOnNoncomputable\)',log.read_text())))):
            if re.match(r'(?:private |protected )?def ',lines[number-1]):
                changes.append({'line':number,'declaration':lines[number-1].strip()})
                lines[number-1]=lines[number-1].replace('def ','noncomputable def ',1)
        if not changes:
            print('STOP '+name+' '+str(log),flush=True);sys.exit(data['exit'])
        source.write_text(''.join(lines))
        (d/'logs'/(label+'-migration.json')).write_text(json.dumps({'module':module,'before_sha256':before,'after_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'changes':changes},indent=2)+'\n')
        print('MIGRATE '+name+' '+str(changes),flush=True);attempt+=1
