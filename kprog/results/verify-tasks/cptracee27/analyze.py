import csv, hashlib, json, re, subprocess
from pathlib import Path
raw = Path('/workspaces/kprog-raw/cptracee27')
prior = Path('/workspaces/kprog-raw/cptracee25')
row = next(csv.reader((prior / 'requests.tsv').open(), delimiter='\t'))
key = row[0] + '-' + row[2]
gen = prior / 'gen-candidate' / key
proof = gen / 'trusted_x86.proof.o'
metadata = json.loads(Path(row[5]).read_text())
lookup = json.loads((raw / 'lookup.json').read_text())
text = subprocess.check_output(['objdump', '-dr', '-Mintel', str(proof)], text=True)
instructions = {}
for line in text.splitlines():
    m = re.match(r'\s*([0-9a-f]+):\s+((?:[0-9a-f]{2}\s+)+)\s*(.*)', line)
    if m and m[3]:
        instructions[int(m[1], 16)] = m[3]
expected = {0x49f:'call', 0x4a7:'jne', 0x51f:'mov', 0x20ed:'mov', 0x2121:'mov', 0x24eb:'mov', 0x24ee:'add', 0x2501:'xor', 0x2503:'cmp', 0x250a:'je', 0x250c:'lea', 0x2510:'movzx', 0x2514:'mov', 0x2518:'mov', 0x251b:'test', 0x251e:'jne'}
for pc, op in expected.items():
    assert instructions[pc].startswith(op), (hex(pc), instructions.get(pc))
assert '0x118' in instructions[0x24ee]
assert '0xfff' in instructions[0x2503]
assert '[rdx+rcx*1]' in instructions[0x2510]
assert '2503' in instructions[0x251e]
map_shape = next(m for m in metadata['maps'] if m['name'] == 'proc_info_map')
base, size, count = 0x118, map_shape['value_size'], 0xfff
assert size == 368
summary = {
 'request':key, 'app':'tracee',
 'generation':json.loads((gen/'gen.json').read_text()),
 'proof_object':str(proof), 'proof_sha256':hashlib.sha256(proof.read_bytes()).hexdigest(),
 'map_shape':map_shape,
 'native_instructions':{hex(pc):instructions[pc] for pc in expected},
 'source_pointer_provenance':[
  'P0x493 proc_info_map relocation; P0x49f bpf_map_lookup_elem relocation.',
  'P0x4a7 nonnull result branches to P0x51f, bypassing missing-entry initialization.',
  'P0x51f saves map value pointer to [rsp+0x40].',
  'P0x20ed and P0x2121 restore that pointer in R13 on both branches.',
  'P0x24eb copies R13 into RDX; P0x24ee adds 280.'
 ],
 'loop':{'index_initial':0, 'stop_index':count, 'load_index_min':0,
         'load_index_max':count-1, 'early_exit':'loaded byte equals zero',
         'mask':None, 'request_length':None},
 'map_interval':{'value_size':size, 'base_offset':base,
  'remaining_bytes':size-base, 'maximum_load_offset':base+count-1,
  'maximum_in_value_index':size-base-1,
  'first_index_outside_value':size-base},
 'source_references':{
  'call':'vendor/bpf/tracee/pkg/ebpf/c/tracee.bpf.c:7428',
  'copy_size':'vendor/bpf/tracee/pkg/ebpf/c/common/buffer.h:302',
  'maximum_string_size':'vendor/bpf/tracee/pkg/ebpf/c/common/consts.h:7',
  'pathname_extent':'vendor/bpf/tracee/pkg/ebpf/c/types.h:272,313',
  'native_string_loop':'vendor/bpf/native-helpers.h:237-257',
  'separate_writer':'vendor/bpf/tracee/pkg/ebpf/c/tracee.bpf.c:4601-4602',
  'missing_entry_initialization':'vendor/bpf/tracee/pkg/ebpf/c/common/context.h:72-86'},
 'input_contract':{
  'recorded_fields':sorted(metadata),
  'proc_info_content_precondition':None,
  'separate_writer_invariant':'64-byte pathname is NUL-terminated by the writer; zero initialization also supplies a terminator.',
  'scope':'The request supplies map shape, with no pathname-content premise. Existing-entry lookup bypasses local zero initialization. A separate-program writer invariant is not a local numeric bound.'},
 'conclusion':'P permits indices beyond the map extent under the per-program map-shape contract when no earlier NUL is established. This is a source-contract cause; it does not establish an observed whole-application overread.',
 'retained_verdict':{k:lookup[k] for k in ['B_digest','key','verdict','task','time','log','matching_loads']},
 'retained_checker':{'first_refusal_instruction':64313,'processed':3482258,'stack':'472+16'},
 'new_generations':0,'new_loads':0,'production_changes':0,
 'counts':{'tracee_named_request':{'before_accepted':0,'after_accepted':0,'total':1}}
}
(raw/'instruction-evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
(raw/'native-selected.txt').write_text('\n'.join(f'P{pc:#x}: {instructions[pc]}' for pc in expected)+'\n')
print(json.dumps({'request':key,'index':[0,count-1],'map_remaining':size-base,'retained':lookup['verdict'],'checked_native_instructions':len(expected)}))
