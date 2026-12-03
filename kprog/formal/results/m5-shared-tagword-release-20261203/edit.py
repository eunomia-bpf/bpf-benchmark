from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-formal26/kprog/formal/KProgFormal/ClightRefinement')
for name in ['X86ReleaseOuterComplete','X86ReleaseOuterCacheFrame']:
 p=root/(name+'.lean'); s=p.read_text()
 s=s.replace('(same : after.access = before.access) (frame : X86ReleaseProvider.Frame stack before after)', '(tagSeparate : ∀ slot, (places.tag slot).1 ≠ stack)\n    (same : after.access = before.access) (frame : X86ReleaseProvider.Frame stack before after)')
 marker='    exact (X86ReleaseProvider.access_rights before after same _ _ _ _).trans (view.metadata.pointer_rights slot)'
 assert s.count(marker)==1
 s=s.replace(marker,marker+'''\n  · intro slot
    obtain ⟨word, read⟩ := view.metadata.words slot
    exact ⟨word, (frame .Mint64 (places.tag slot).1 _ (tagSeparate slot)).trans read⟩''')
 s=s.replace('(metadataSeparate : X86CallFrameComplete.Separated binding places) (available', '(metadataSeparate : X86CallFrameComplete.Separated binding places)\n    (quiet : X86CallFrameComplete.Nonvolatile ge places) (available')
 s=s.replace('metadataSeparate available','metadataSeparate quiet available')
 s=s.replace('⟨n, after, completed, finalView, access, frontier, frame⟩','⟨after, completed, finalView, access, frontier, frame⟩')
 s=s.replace('metadataSeparate middleView.metadata','metadataSeparate quiet middleView.metadata')
 s=s.replace('star_trans firstRun completed.sound','star_trans firstRun completed')
 if name=='X86ReleaseOuterComplete':
  s=s.replace('(metadataSeparate : X86CallFrameComplete.Separated binding places)', '(tagSeparate : ∀ slot, (places.tag slot).1 ≠ stack)\n    (metadataSeparate : X86CallFrameComplete.Separated binding places)')
  s=s.replace('bindingSeparate cellsSeparate firstAccess firstFrame','bindingSeparate cellsSeparate tagSeparate firstAccess firstFrame')
  s=s.replace('bindingSeparate cellsSeparate metadataSeparate','bindingSeparate cellsSeparate tagSeparate metadataSeparate')
 else:
  s=s.replace('bindingSeparate cellsSeparate firstAccess firstFrame','bindingSeparate cellsSeparate (fun slot => Ne.symm (cacheOutside slot).1) firstAccess firstFrame')
 p.write_text(s)
