"""Extract selected instruction and object facts from retained P and B records."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

RAW = Path('/workspaces/kprog-raw/xtetlimit157')
OLD = Path('/workspaces/kprog-raw/xtetlimit155/candidate2-gen')
REQUESTS = ['post-13aOPX', 'post-1O5BCt']
proofs = [OLD / ('x86_kvm_corpus_20261201_164031_677736-' + q) / 'trusted_x86.proof.o' for q in REQUESTS]
identities = [{'request': q, 'path': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for q, p in zip(REQUESTS, proofs)]
assert identities[0]['sha256'] == identities[1]['sha256']
s = subprocess.check_output(['objdump', '-dr', '-z', '--insn-width=16', '-Mintel', str(proofs[0])], text=True, stdin=subprocess.DEVNULL)
rows = {}
relocations = []
for line in s.splitlines():
    m = re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*(.*)', line)
    if m:
        rows[int(m[1],16)] = m[2].strip()
    elif 'R_X86_64' in line:
        relocations.append(line.strip())
expected = {
 0x45b: 'mov    DWORD PTR [r14+0x6410],0x1000',
 0x58e: 'mov    eax,DWORD PTR [r14+0x6410]',
 0x595: 'lea    r15d,[rax-0xa]',
 0x599: 'mov    DWORD PTR [r14+0x6410],r15d',
 0x624: 'mov    eax,DWORD PTR [r14+0x6410]',
 0x62b: 'mov    DWORD PTR [rsp+0x78],eax',
 0x9d1: 'mov    DWORD PTR [rsp+0x78],edi',
 0xb3d: 'mov    r15d,DWORD PTR [rsp+0x78]',
 0xb55: 'mov    eax,0x1000',
 0xb5a: 'sub    eax,r15d',
 0xb75: 'sub    r12d,0x7f',
 0xb7e: 'cmovb  ebp,r15d',
 0xb82: 'cmovb  r12d,eax',
 0xcc4: 'lea    rdi,[r14+0x6390]',
 0xccb: 'add    rbx,r12',
 0xcdd: 'mov    ecx,ebp',
 0xce4: 'mov    rax,QWORD PTR [rbx+rax*1]',
 0xce8: 'mov    QWORD PTR [rdi+rdx*1],rax',
 0x2b3f: 'mov    DWORD PTR [rbx+0x38],eax',
}
for pc, asm in expected.items():
    assert rows[pc] == asm, (hex(pc), rows[pc], asm)
selected_ranges = [(0x45b,0x45b),(0x50f,0x516),(0x58e,0x5e3),(0x61a,0x62f),
                   (0x991,0x9f5),(0xa3d,0xa6f),(0xaae,0xab9),(0xadd,0xb97),
                   (0xcc4,0xcf7),(0x2b0f,0x2b74),(0x2bb9,0x2bc2),(0x2bfd,0x2c09)]
selected = [{'P':hex(pc),'instruction':asm} for pc,asm in rows.items() if any(lo<=pc<=hi for lo,hi in selected_ranges)]
helpers = [line for line in relocations if 0x45b <= int(line.split(':')[0],16) <= 0x624]
art = json.loads((proofs[0].parent/'artifacts.json').read_text())
maps = [m for m in art['maps'] if m['name'] in {'buffer_heap_map','process_call_heap'}]
mapping = json.loads(Path('/workspaces/kprog-raw/xtetlimit156/mapping.json').read_text())
b = {str(n): mapping[str(n)] for n in [970,2282,2283,2290,2292,16896]}
data = dict(native_sha256=art['native_sha256'], proof_objects=identities,
            candidate_commit='48db5d7fa7e13355bd01a4bbaadf5f0d121c33e9', maps=maps,
            exact_access=dict(P='0xce4',B=16896,width=8,base_object='buffer_heap_map',
                              base_object_bytes=4352,logical_region_bytes=4096,
                              offset='remaining + max((4096 - remaining) - 127, 0) + chunk',
                              qword_offset_interval=[0,4088],destination_offset=25488),
            instructions=selected, helper_relocations_before_reload=helpers, retained_B=b)
data.update({'pre_reload_effects': {'count_initialization': {'P': '0x45b', 'map': 'process_call_heap', 'offset': 25616, 'width': 4, 'value': 4096}, 'count_update': {'load_P': '0x58e', 'subtract_P': '0x595', 'store_P': '0x599', 'subtract': 10, 'result': 4086}, 'other_map_writes': [{'P': '0x5a5', 'map': 'process_call_heap', 'offset': 25620, 'width': 4}, {'P': '0x5d2', 'map': 'buffer_heap_map', 'offset': 4086, 'width': 8}, {'P': '0x5d9', 'map': 'buffer_heap_map', 'offset': 4094, 'width': 2}], 'helper_destinations': [{'call_P': '0x49e', 'stack_offset': 184, 'width': 8}, {'call_P': '0x4f1', 'stack_offset': 192, 'width': 8}, {'call_P': '0x541', 'stack_offset': 64, 'width': 8}, {'call_P': '0x576', 'stack_offset': 64, 'width': 8}], 'map_origins': {'process_call_heap': {'relocation_P': '0x22', 'lookup_P': '0x2e', 'saved_register_P': '0x3c', 'register': 'r14'}, 'buffer_heap_map': {'relocation_P': '0x439', 'lookup_P': '0x445', 'saved_register_P': '0x458', 'register': 'r13'}}}, 'callback_context': {'main_context': 'rsp+0x40', 'callback_base': 'rbx', 'buffer_base_field': 16, 'cursor_field': 48, 'remaining_field': 56, 'flag_field': 60, 'inline_remaining_store_P': '0x9d1', 'callback_remaining_store_P': '0x2b3f', 'cursor_store_P': ['0xa40', '0xa57', '0xa72', '0xab1', '0x2bb9', '0x2c02', '0x2c4d']}})
data["exact_access"]["precondition"] = "R > 0 and C >= 8; R=0 leaves a zero final copy count"
data["arithmetic_check"] = json.loads((RAW/"arithmetic-check.json").read_text())
(RAW/'instruction-evidence.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(dict(proof_objects=len(proofs),equal_proof_hashes=True,
                      asserted_instructions=len(expected),selected_instructions=len(selected),
                      helper_relocations_before_reload=len(helpers),source_access='P0xce4',width=8)))
