import KProgFormal.ClightRefinement.X86ProducerPushMetadataClearAddress
#reduce KProgFormal.ClightRefinement.X86CallFrameClearWord.readIdent 5
#reduce KProgFormal.ClightRefinement.X86CallFrameClearWord.wordIdent 5
#reduce KProgFormal.ClightRefinement.X86CallFrameClearWord.valueIdent 5
#reduce KProgFormal.ClightRefinement.X86CallFrameClearWord.writeIdent 5
#reduce KProgFormal.ClightRefinement.X86CallFrameClearWord.pointerIdent 5
example : KProgFormal.ClightRefinement.X86ProducerPushMetadataSource.clear 5 = KProgFormal.ClightRefinement.X86CallFrameStages.clear 5 := by rfl
