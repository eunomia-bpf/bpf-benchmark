import KProgFormal.ClightRefinement.X86ProducerStackBaseProvider

open KProgFormal.ClightRefinement

#print axioms X86ProducerStackBaseReturn.returned
#print axioms X86ProducerStackBaseReturn.stored
#print axioms X86ProducerStackBaseReturn.execute
#print axioms X86ProducerStackBaseProvider.execute

/-- The reached provider result preserves the original shared-word read. -/
theorem shared_word_read (before memory : CC.Mem) (le : CC.TempEnv) (k : CC.Cont)
    (base : X86ProducerHeaderLocals.SourceLocal X86ProducerLayout.ge.genv_cenv before 9)
    (cache : X86ProducerHeaderLocals.SourceLocal X86ProducerLayout.ge.genv_cenv before 1)
    (result : X86ProducerStackBaseProvider.Result before memory le k base cache)
    (source : X86ProducerHeaderLocals.SourceLocal X86ProducerLayout.ge.genv_cenv before 8)
    (read : CC.Mem.load .Mint64 memory source.block 0 = some (.Vlong 0)) :
    CC.Mem.load .Mint64 result.after source.block 0 = some (.Vlong 0) := by
  exact (result.shared_word source).trans read

#print axioms shared_word_read
