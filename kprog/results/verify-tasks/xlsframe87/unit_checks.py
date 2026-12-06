from pathlib import Path
import json, sys
sys.path.insert(0, '/var/tmp/kprog-worktrees/kprog-xlsframe87/kprog')
from scalar_payload_layout import layout_scalar_payloads
from verifier_shaping import machine_blocks, register_effects
head = """---
  @__x86_sim_stack_arena = internal global [8 x i64] zeroinitializer
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
"""
cases = {
'constant': ("""  bb.0:
    $r1 = MOV_ri 7
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET $r2
""", 1),
'address': ("""  bb.0:
    $r1 = LD_imm64 @global
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET $r2
""", 0),
'numeric_join': ("""  bb.0:
    successors: %bb.1, %bb.2
  bb.1:
    successors: %bb.3
    $r1 = MOV_ri 7
  bb.2:
    successors: %bb.3
    $r1 = MOV_ri 9
  bb.3:
    $r1 = ADD_ri $r1, 1
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET $r2
""", 1),
'mixed_join': ("""  bb.0:
    successors: %bb.1, %bb.2
  bb.1:
    successors: %bb.3
    $r1 = MOV_ri 7
  bb.2:
    successors: %bb.3
    $r1 = LD_imm64 @global
  bb.3:
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET $r2
""", 0),
'call_clears_fact': ("""  bb.0:
    $r1 = MOV_ri 7
    JAL 1
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET $r2
""", 0),
'uninitialized_reload': ("""  bb.0:
    $r1 = LDD %stack.0, 0
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET $r2
""", 0),
'cycle_no_seed': ("""  bb.0:
    successors: %bb.1
  bb.1:
    successors: %bb.1
    STD $r1, %stack.0, 0
    $r1 = LDD %stack.0, 0
    RET $r1
""", 0),
}
input_decl='  @kprog_unspecified_input = external dso_local global [0 x i64], section ".ksyms", align 8\n'
head=head.replace('stack:',input_decl+'stack:')
base="""  bb.0:
    $r3 = LD_imm64 @kprog_unspecified_input
    $r1 = LDD $r3, 0 :: (volatile load (s64) from @kprog_unspecified_input)
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    RET $r2
"""
cases.update({
 'scalar_input':(base,1),
 'input_copy':(base.replace('    $r1 = LDD $r3','    $r4 = COPY $r3\n    $r1 = LDD $r4'),1),
 'root_clobbered':(base.replace('    $r1 = LDD','    $r3 = COPY $r5\n    $r1 = LDD'),0),
 'call_clobbers_root':(base.replace('    $r1 = LDD','    JAL 1\n    $r1 = LDD'),0),
 'other_symbol':(base.replace('LD_imm64 @kprog_unspecified_input','LD_imm64 @other'),0),
 'nonzero_offset':(base.replace('LDD $r3, 0','LDD $r3, 8'),0),
 'unproven_predecessor':(base.replace('    $r1 = LDD','    successors: %bb.1\n  bb.1:\n    $r1 = LDD'),0),
 'root_self_overwrite':(base.replace('    $r1 = LDD','    $r3 = LDD $r3, 0\n    $r1 = LDD'),0),
})
rows=[]
for name,(body,expected) in cases.items():
    output,report=layout_scalar_payloads([head+body],machine_blocks,register_effects)
    if name == 'scalar_input':assert 'LDD $r3, 0 :: (volatile load' in output[0]
    actual=sum(x['full_scalar_components'] for x in report)
    rows.append(dict(case=name,expected=expected,actual=actual,passed=actual==expected))
Path('/workspaces/kprog-raw/xlsframe87/unit-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
assert all(x['passed'] for x in rows), rows
print(f'{len(rows)} numeric spill propagation checks passed')

_,report=layout_scalar_payloads([(head+base).replace(input_decl,'')],machine_blocks,register_effects)
assert sum(x['full_scalar_components'] for x in report)==0
print('Missing declaration stays unproved')
