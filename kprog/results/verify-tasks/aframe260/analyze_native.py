"""Extract the seven retained requests' native copy-extent evidence."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import hashlib, json, re, struct
RAW = Path('/workspaces/kprog-raw/aframe260')
REPO = Path('/workspaces/repository')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def native_data(path, entry):
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        symbols = list(elf.get_section_by_name('.symtab').iter_symbols())
        symbol = next(x for x in symbols if x.name == entry)
        text = elf.get_section(symbol['st_shndx']).data()[symbol['st_value']:symbol['st_value'] + symbol['st_size']]
        table = next(x for x in symbols if x.name == 'type_size_table')
        section = elf.get_section(table['st_shndx'])
        data = section.data()[table['st_value']:table['st_value'] + table['st_size']]
        return text, data, symbol['st_value'], section.name
rows = [x.split('\t') for x in Path('/workspaces/kprog-raw/aframe253/requests.tsv').read_text().splitlines()]
previous = {x['request']: x for x in json.loads((REPO / 'kprog/results/verify-tasks/aframe255/instruction-evidence.json').read_text())}
layouts = {x['name']: x for x in json.loads((RAW / 'native-type-layouts.json').read_text())}
base = layouts['task_info']['fields']['syscall_data'] + layouts['syscall_data']['fields']['args'] + 5 * 8
assert base == 152 and layouts['task_info']['size'] == 200
facts = []
for row in rows:
    run, app, post, entry, native, metadata = row[:6]
    key = run + '-' + post
    native, metadata = Path(native), Path(metadata)
    text, table, start, section = native_data(native, entry)
    values = list(struct.unpack('<16I', table))
    md = json.loads(metadata.read_text())
    assert md['globals']['type_size_table'] == table.hex()
    assert next(m['value_size'] for m in md['maps'] if m['name'] == 'task_info_map') == 200
    assert values == [0,4,4,8,8,2,1,8,0,8,0,0,0,2,88,0]
    proof = Path('/workspaces/kprog-raw/aframe253/candidate-gen') / key / 'trusted_arm64.proof.o'
    with proof.open('rb') as stream:
        linked = ELFFile(stream).get_section_by_name('.text').data()
    is_exit = post == 'post-zxouP5'
    spans = [(0x1c88,0x1cd8),(0x1cd8,0x1cf0),(0x1dcc,0x1e1c),(0x1e40,0x1e60)] if is_exit else [(0x1da4,0x1e00),(0x1e00,0x1e5c),(0x1f74,0x1f9c)]
    # The instruction spans refer directly to the captured native entry too.
    assert all(text[a:b] == linked[a:b] for a,b in spans)
    n = values[14]
    pointer_selected = bool((1 << 14) & 0xa880)
    value_selected = bool((1 << 14) & 0x177e)
    assert not pointer_selected and not value_selected and 14 not in (11,13,15)
    size_guard_skips = (((n - 111) & 0xffffffff) + 110) < (1 << 32)
    assert not size_guard_skips
    offsets, offset = [], 0
    while True:
        offsets.append(offset)
        if offset + 16 > n:
            break
        offset += 8
    assert offsets == list(range(0,81,8)) and 48 in offsets
    prior = previous[key]
    asm = (RAW / (post + '-native-disassembly.txt')).read_text().splitlines()
    windows = []
    for a,b in spans:
        lines=[]
        for line in asm:
            match=re.match(r'\s*([0-9a-f]+):\s',line)
            if match and a <= int(match.group(1),16) < b:
                lines.append(line.strip())
        windows.append({'start':hex(a),'end_exclusive':hex(b),'native_entry_bytes_equal_proof':True,'instructions':lines})
    facts.append({'request':key,'entry':entry,'native_P':str(native),'native_P_sha256':sha(native),'native_entry_section_offset':hex(start),'metadata':str(metadata),'metadata_sha256':sha(metadata),'table_section':section,'table_values':values,'native_proof':str(proof),'native_proof_sha256':sha(proof),'native_path_instruction_windows':windows,'selected_type':14,'selected_length':n,'pointer_mask_selects':pointer_selected,'value_mask_selects':value_selected,'default_case_preserves_length':True,'native_size_guard_skips':size_guard_skips,'last_argument_base_offset':base,'copy_offsets':offsets,'first_map_extent_crossing':{'offset':base+48,'width':8,'map_value_size':200},'retained_B_source_commit':prior['source_commit'],'retained_B':prior['B'],'retained_B_sha256':prior['B_sha256'],'retained_verdict':prior['retained_verdict'],'retained_task':prior['retained_task'],'index_key':prior['index_key'],'B_instruction':prior['B_instruction'],'P_instruction':prior['anchor']['P'],'processed':prior['processed'],'stack_bytes':prior['stack_bytes'],'retained_log':prior['log']})
result={'classification':'native copy extent admitted by declared map schema','reachability_scope':'A static path through P under declared map-value types, not a claim that the captured workload chose this field type. event_config.field_types is copied from the configuration map without a narrower type or length contract. Existing admission and policy guards must pass.','source_layouts':layouts,'layout_extracted_from_native_P':rows[0][4],'layout_extracted_from_native_P_sha256':sha(Path(rows[0][4])),'source_references':[{'path':str(REPO / path),'sha256':sha(REPO / path)} for path in ['vendor/bpf/tracee/pkg/ebpf/c/common/buffer.h','vendor/bpf/tracee/pkg/ebpf/c/common/context.h','vendor/bpf/tracee/pkg/ebpf/c/common/probes.h','vendor/bpf/tracee/pkg/ebpf/c/maps.h','vendor/bpf/tracee/pkg/ebpf/c/types.h']],'requests':facts,'generation_runs':0,'loads':0,'production_changes':0}
(RAW/'native-records.json').write_text(json.dumps(result,indent=2)+'\n')
print('Native evidence:',len(facts),'requests; table length',n,'B beyond map extent at',base+48,'; no generation or loads')
