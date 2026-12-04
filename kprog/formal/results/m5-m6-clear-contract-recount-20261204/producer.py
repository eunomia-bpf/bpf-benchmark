from pathlib import Path
F=Path('kprog/formal/KProgFormal/ClightRefinement')
for n in ['X86ProducerHeaderSource','X86ProducerHeaderViews','X86ProducerHeaderRhs','X86ProducerGhostStore']:
 p=F/(n+'.lean');s=p.read_text().replace('CC.tarray (CC.tvolatile CC.tulong) 1','CC.tarray CC.tulong 1')
 if n=='X86ProducerHeaderSource':s=s.replace('else if i.val = 8 then CC.tptr (CC.tvolatile CC.tulong)','else if i.val = 8 then CC.tptr CC.tulong')
 if n=='X86ProducerHeaderRhs':s=s.replace('decays the volatile shared','decays the numeric shared')
 p.write_text(s)
p=F/'X86ProducerGhostSource.lean';s=p.read_text().replace('if i.val = 0 then CC.tvolatile CC.tulong','if i.val = 0 then CC.tulong')
s=s.replace('def assignment (i : Fin 7) : CC.Stmt := .Sbuiltin none (.EF_vstore .Mint64)\n  [CC.tptr (storeType i), storeType i] [address i, .Econst_int 0 CC.tint]', '''def assignment (i : Fin 7) : CC.Stmt :=
  if i.val = 0 then .Sassign
    (.Ederef (.Ebinop .Oadd
      (.Evar (X86ProducerHeaderSource.localName (row i)) (X86ProducerHeaderSource.localType (row i)))
      (.Econst_int 0 CC.tint) (CC.tptr (storeType i))) (storeType i))
    (.Econst_int 0 CC.tint)
  else .Sbuiltin none (.EF_vstore .Mint64)
    [CC.tptr (storeType i), storeType i] [address i, .Econst_int 0 CC.tint]''')
s=s.replace('The shared tag word and six pointers retain their original volatile stores.','The shared tag word uses its ordinary assignment and the six pointers retain their volatile stores.')
p.write_text(s)
p=F/'X86ProducerGhostStore.lean';s=p.read_text().replace('Each genuine volatile tag-word/null-pointer store','Each genuine tag-word/null-pointer store')
a=s.index('    unfold assignment\n');b=s.index('  refine ⟨after,',a);old=s[a:b];old=old.replace('    unfold assignment\n','    simp only [assignment,zero,ite_false]\n')
# The existing builtin proof remains the nonzero arm.
s=s[:a]+'''    by_cases zero : i.val = 0
    · have index : i = 0 := Fin.ext zero
      subst i
      apply CC.doStep_sound
      have bound := (locals 0).binding
      change (allocation ge.genv_cenv before).1.get X86_program_profile_bpf.___x86_stack_value_tagw =
        some ((locals 0).block,CC.tarray CC.tulong 1) at bound
      simp +decide only [assignment,row,storeType,CC.doStep,CC.doEvalExpr,CC.doEvalLvalue,
        CC.lvalOfVar,bound,CC.doDerefLoc,CC.doAssignLoc,CC.accessMode,CC.typeof,
        X86ProducerHeaderSource.localName,X86ProducerHeaderSource.localType,
        CC.Cop.semBinaryOperation,CC.Cop.semAdd,CC.Cop.classifyAdd,CC.Cop.semAddPtrInt,
        CC.Cop.ptrofsOfInt,CC.Cop.semCast,CC.Cop.classifyCast,CC.Cop.castIntLong,
        CC.tarray,CC.tulong,CC.tint,CC.tptr,CC.typeconv,CC.removeAttributes,CC.tattr,
        CC.Mem.storev,CC.sizeof,CC.Archi.ptr64,ite_true,ite_false]
      change (match CC.Mem.store .Mint64 memory (locals 0).block 0 (.Vlong 0) with
        | some m => some (CC.E0,CC.State.State producer .Sskip (.Kseq rest k)
            (allocation ge.genv_cenv before).1 le m)
        | none => none) = _
      rw [stored]
    ·
'''+''.join('  '+line+'\n' for line in old.rstrip().splitlines())+s[b:]
p.write_text(s)
