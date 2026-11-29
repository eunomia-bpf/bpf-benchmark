"""Check tracepoint branch destinations and relocation changes in captured code."""
from pathlib import Path
import datetime
import json
import re
import struct

HERE=Path(__file__).resolve().parent


def rows(path):
    result=[]
    for line in path.read_text().splitlines():
        match=re.match(r'^\s*([0-9a-f]+):\t(\S+)\s*(.*)$',line)
        if match:
            result.append(dict(offset=int(match[1],16),op=match[2],args=match[3]))
    return result


def target(plan,address):
    helpers=sorted({x['name'] for x in plan['helpers'] if x['addr']==address})
    if helpers:
        return dict(helpers=helpers)
    return dict(lookup_shapes=sorted({(x['kind'],x['key_offset']) for x in plan['lookup_maps'] if x['target_addr']==address}))


def main():
    comparison=json.loads((HERE/'live-tracepoint-comparison.json').read_text())
    captured=json.loads((HERE/'captured-code-v3.json').read_text())
    old=next(x for c in captured['captures'] for x in c['selected'] if x['entry']=='generic_tracepoint_event')
    new=comparison['comparisons'][0]
    folder=(HERE/new['blob']).parent
    aa=list(struct.iter_unpack('<IIQ',bytes.fromhex(old['relocations_hex'])))
    bb=list(struct.iter_unpack('<IIQ',(folder/(new['key']+'.relocs.bin')).read_bytes()))
    assert len(aa)==len(bb)
    changes=[dict(index=i,old_offset=a[0],new_offset=b[0],old=target(old['plan'],a[2]),new=target(new['plans'][0],b[2])) for i,(a,b) in enumerate(zip(aa,bb)) if target(old['plan'],a[2])!=target(new['plans'][0],b[2])]
    assert len(changes)==2
    before=rows(HERE/'live-compare-earlier-tracepoint.dis'); after=rows(HERE/('live-compare-'+new['key']+'.dis'))
    removed=set()
    for change in changes:
        i=next(i for i,x in enumerate(after) if x['offset']==change['new_offset'])
        assert after[i]['op']=='call'
        block=after[i+1:i+4]
        assert [(block[0]['op'],block[0]['args']),(block[2]['op'],block[2]['args'])]==[('test','%rax,%rax'),('add','$0x38,%rax')]
        assert block[1]['op']=='je' and int(block[1]['args'],16)==after[i+4]['offset']
        removed.update(range(i+1,i+4))
    keep=[x for i,x in enumerate(after) if i not in removed]
    assert len(before)==len(keep)
    ai={x['offset']:i for i,x in enumerate(before)};bi={x['offset']:i for i,x in enumerate(keep)}
    ai[old['blob_bytes']]=len(before);bi[new['bytes']]=len(keep)
    jumps=0
    for x,y in zip(before,keep):
        assert x['op']==y['op'],(x,y)
        if x['op'].startswith('j') and re.fullmatch(r'0x[0-9a-f]+',x['args']):
            assert ai[int(x['args'],16)]==bi[int(y['args'],16)],(x,y)
            jumps+=1
        elif x['op']!='call':
            assert x['args']==y['args'],(x,y)
    result=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),earlier_image='6b88c0ba4c22',fresh_image='518695727325',relocation_count=len(aa),changed_relocations=changes,added_postprocessing_instructions=len(removed),remaining_instruction_count=len(before),mapped_direct_branch_targets_checked=jumps,other_instructions_and_mapped_branch_destinations_equal=True,captured_constants_equal=new['constants_equal'],capture_guest_status=comparison['guest']['status'],capture_guest_exception=comparison['guest'].get('exception'),scope='Offline review of retained usable first cache capture. Guest duplicate-intermediate-proof error is retained; transport rc0 alone was insufficient and reader corrected7826a6f4d. Current-image evidence is separate from rotate4ac; raw binding state and runtime timing attribution remain separate.')
    (HERE/'live-tracepoint-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
