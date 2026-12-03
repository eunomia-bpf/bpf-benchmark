from pathlib import Path
p=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86ProducerRaxPrefix.lean')
s=p.read_text()
s=s.replace("/-- The SAME original call's618-step initialization, actual provider outcome", "/-- The SAME original call's initialization closure, actual provider outcome")
s=s.replace('    X86ProducerContextSource.Typed contextValues', '    (\u2200 source : SourceLocal ge.genv_cenv before (8 : Fin 19),\n      CC.Mem.load .Mint64 after source.block 0 = some (.Vlong 0)) \u2227\n    X86ProducerContextSource.Typed contextValues',1)
s=s.replace('prefixRun, abiReads, ghostReads, typed, prefixInputs', 'prefixRun, abiReads, ghostReads, tagWord, typed, prefixInputs')
s=s.replace('have names : \u2200 i : Fin 12,','have names : \u2200 i : Fin 7,')
s=s.replace('valueStored, tagStored, valueRead, tagRead, ?_, ?_, typed,','valueStored, tagStored, valueRead, tagRead, ?_, ?_, ?_, typed,')
s=s.replace('star_trans prefixRun.sound returnRun','star_trans prefixRun returnRun')
anchor='  \u00b7 intro i\n    exact (context_preserved _ _ i).trans (prefixInputs i)'
assert s.count(anchor)==1
s=s.replace(anchor,'''  \u00b7 intro source
    have sourceCache := separate before source cache (by decide +kernel)
    have sourceGprs := separate before source gprs (by decide +kernel)
    exact (outside _ _ _ sourceGprs).trans ((outcome.frame _ _ _ sourceCache).trans (tagWord source))
'''+anchor)
p.write_text(s)
