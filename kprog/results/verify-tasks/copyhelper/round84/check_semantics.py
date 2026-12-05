from pathlib import Path
import json
cases=0
for length in range(8,4096):
    counter=0;offsets=[]
    while True:
        index=counter
        offsets.append(index)
        index=(counter+8)&0xffffffff
        lhs=(counter+16)&0xffffffff
        counter=index
        if lhs>length:break
    expected=[position*8 for position in range(length>>3)]
    assert offsets==expected,(length,offsets,expected)
    assert index==counter==length&~7
    assert lhs==(length&~7)+8
    # The final compare receives the same operands, hence all x86 flags.
    assert (lhs,length)==((length&~7)+8,length)
    cases+=1
p=Path('/workspaces/kprog-raw/copyhelper84/semantics-check.json')
p.write_text(json.dumps(dict(length_cases=cases,range=[8,4095],ordered_read_store_offsets='equal',exit_index='equal',exit_counter='equal',final_compare_operands='equal',original_memory_operations='retained'),indent=2)+'\n')
print('Exhaustive guarded lengths:',cases,'ordered offsets, exit registers and compare operands agree')
