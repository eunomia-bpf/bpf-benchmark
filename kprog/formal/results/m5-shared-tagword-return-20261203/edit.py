from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-formal27/kprog/formal/KProgFormal/ClightRefinement')
for name in ['X86ReleaseReturn','X86ReleaseReturnCacheFrame']:
 p=root/(name+'.lean'); s=p.read_text()
 marker='    (metadataSeparate : X86CallFrameComplete.Separated binding places)'
 assert s.count(marker)==2
 s=s.replace(marker,marker+'\n    (quiet : X86CallFrameComplete.Nonvolatile ge places)')
 s=s.replace('metadataSeparate available view','metadataSeparate quiet available view')
 if name=='X86ReleaseReturn':
  s=s.replace(marker,'    (tagSeparate : ∀ slot, (places.tag slot).1 ≠ stack)\n'+marker)
  s=s.replace('bindingSeparate cellsSeparate metadataSeparate','bindingSeparate cellsSeparate tagSeparate metadataSeparate')
 p.write_text(s)
