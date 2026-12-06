from pathlib import Path
import json, random, time
base=Path('/workspaces/kprog-raw/xframe84/semantic-check.py').read_text()
exec(compile(base[:base.index('for case in range(1000):')], '<execution-model>', 'exec'))
rng=random.Random(85)
started=time.time()
runs=changes=0
for case in range(1000):
    mask=rng.choice([0,1,3,5,7,255,65535,2147483647,-1,-2])
    offset=rng.choice([0,1,-1,172,-2147483648,2147483647])
    delta=rng.choice([-24,-16,-8,0,8,16,24,1,2,4,256])
    word=bool(rng.randrange(2))
    before=f'    $r5 = ADD_ri killed $r5, {offset}\n'
    before+=f'    ${"w" if word else "r"}5 = AND_ri{"_32" if word else ""} killed ${"w" if word else "r"}5, {mask}'
    source=fixtures.example().replace('    $r5 = ADD_ri killed $r5, 172',before)
    update=('    $r6 = LDD %stack.0, 0\n'
            f'    $r6 = ADD_ri killed $r6, {delta}\n'
            '    STD $r6, %stack.0, 0\n')
    source=source.replace('    $r2 = LDD',update+'    $r2 = LDD')
    if case%2:
        source=source.replace('successors: %bb.1','successors: %bb.1, %bb.2')
        source=source.replace('    JMP %bb.1','    JNE_ri $r1, 0, %bb.2\n    JMP %bb.1')
        source=source.replace('  bb.1:', '  bb.2:\n    successors: %bb.1\n'+update+'    JMP %bb.1\n  bb.1:')
    output,records=v.rematerialize_frame_values(source,lifetimes=True)
    changes+=len(records)
    for value in [0,1,7,0x7fffffff,0x80000000,0xffffffff,0x100000003,0xffffffffffffffff,rng.getrandbits(64)]:
        initial={1:value,4:rng.getrandbits(64)}
        if execute(source,initial)!=execute(output,initial): raise AssertionError((case,initial,records))
        runs+=1
result=dict(cfgs=1000,executions=runs,reconstructed_lifetimes=changes,differences=0,seconds=time.time()-started)
Path('/workspaces/kprog-raw/xframe85/semantic-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
