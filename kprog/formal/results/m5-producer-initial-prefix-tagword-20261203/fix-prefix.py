from pathlib import Path
p=Path('/workspaces/repository/kprog/formal/KProgFormal/ClightRefinement/X86ProducerInitialPrefix.lean')
s=p.read_text().replace('all\nthe shared tag word', 'the\nshared tag word')
s=s.replace('closure. Every ABI readback survives via actual allocated-name separation;\nno provider, permission, initialized view or output heap premise is supplied.', 'closure. Every ABI readback survives via actual allocated-name separation;\nthe shared tag-word read is derived from the original initialization stores.')
a='    (∀ i, CC.Mem.load (chunk i) after (locals i).block 0 = some (value i)) ∧'
b=a+'\n    (∀ source : X86ProducerHeaderLocals.SourceLocal ge.genv_cenv before (8 : Fin 19),\n      CC.Mem.load .Mint64 after source.block 0 = some (.Vlong 0)) ∧'
assert a in s
s=s.replace(a,b).replace('∀ i : Fin 12,', '∀ i : Fin 7,')
p.write_text(s)
