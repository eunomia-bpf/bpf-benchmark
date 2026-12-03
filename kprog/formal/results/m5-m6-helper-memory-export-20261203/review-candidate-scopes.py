from pathlib import Path
import json,hashlib
F=Path('/workspaces/repository/kprog/formal');D=Path('/workspaces/kprog-raw/formal73')
rows=[
('ClightRefinement/Arm64AddImmediateNativeCallRights.lean','KProgFormal.ClightRefinement.Arm64AddImmediate.CallRights.corresponds','Complete actual generic ADD-from-SP call, mature fetched ADD-immediate step and post-call GPR representation; explicit initial storage, pointer origins, cache, fetch/decoding and permissions.','ADD-from-SP domain only; the signature does not quantify all ADD_IMM operand origins/forms.'),
('ClightRefinement/X86AluXorDwordAll.lean','KProgFormal.ClightRefinement.X86AluXorDwordAll.execute','Complete actual ALU_REG call, same canonical XOR step, post-call GPR/flags, silent native events, memory fields and released caller-frame effects. Both equal-register and distinct-register routes compose.','Scalar tag-zero ordinary GPRs, low lanes and 32-bit XOR; other ALU kinds, widths, pointer tags and RSP remain other source contracts.'),
('ClightRefinement/Arm64MovImmediateNative.lean','KProgFormal.ClightRefinement.Arm64MovImmediate.Movz.call_corresponds','Complete Clight MOV_IMM call to the checked native MOVZ result, GPR representation, native events and fault result.','Fin 31 destination, MOVZ zero-shift encoding, supplied producer storage and source-operand binding; other forms have separate source modules.'),
('ClightRefinement/X86NopNative.lean','KProgFormal.ClightRefinement.X86NopNative.execute','Complete original NOP call, unchanged heap, GPR/flag representations and canonical NOP output.','Native NOP/next-PC are supplied; dispatcher and input-program binding are separate.'),
('ClightRefinement/X86NopDispatch.lean','KProgFormal.ClightRefinement.X86NopDispatch.refines','NOP selection through the actual generic dispatcher and canonical native NOP output.','NOP case, with width/handler symbol binding premises; the signature is not an all-operation dispatcher statement.'),
('NativeLinkSourceRefinement.lean','KProgFormal.NativeLinkSourceRefinement.source_wire','Source-extracted record serialization equals the reference wire representation.','The scope does not include final executable-image correctness, the compiler/LTO, platform memory or the whole native program.')]
records=[]
for file,name,scope,boundary in rows:
 p=F/'KProgFormal'/file
 records.append(dict(file=str(p.relative_to(F)),declaration=name,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),observed_signature_scope=scope,remaining_composition=boundary))
candidates=json.loads((D/'mature-step-candidate-scopes.json').read_text())
output=dict(basis='Source signature inventory and direct signature inspection. Current-source root-module compilation is recorded separately. These are representative scopes, not a complete operation census.',candidate_filter=dict(reference_step_signatures=len(candidates['candidates']),also_containing_clight_transition=sum(x['clight_transition_in_signature'] for x in candidates['candidates']),scope='Unindented theorem signatures, including private declarations, ending in := by and containing Reference.X86.step, Reference.AArch64.step or Native.reference_step; other signature spellings and term proofs are outside this filter.'),historical_operation_table='kprog/docs/archive/todo-history-20261122.md:2031-2042',representative_scopes=records,new_complete_obligations=dict(O1=0,O2=0,O4=0))
(D/'candidate-scope-review.json').write_text(json.dumps(output,indent=2)+'\n')
print('representative signature reviews',len(records));print(output['candidate_filter'])
