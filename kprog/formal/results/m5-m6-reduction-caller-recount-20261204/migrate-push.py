from pathlib import Path
f=Path('kprog/formal/KProgFormal/ClightRefinement')
for p in f.glob('X86ProducerPushRsp*.lean'):
 s=p.read_text()
 for a,b in [(254,294),(255,295),(256,296)]:s=s.replace("X86_program_profile_bpf._t'"+str(a),"X86_program_profile_bpf._t'"+str(b))
 p.write_text(s)
p=f/'X86ProducerPushRspSource.lean';s=p.read_text()
a=s.index('noncomputable def stackLoop');b=s.index('\nprivate structure Parts',a)
s=s[:a]+'''private def stackPart (index : Nat) : Lean.Elab.Tactic.TacticM Unit := do
  let original ← Lean.Elab.Term.elabTerm (← `(X86_program_profile_bpf.s_x86_sim_inline_arm_DISP_PUSH_70)) none
  let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf original)
  unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "actual PUSH stack successor changed"
  Lean.Elab.Tactic.closeMainGoal `actual_push_stack_part node.getAppArgs[index]!

noncomputable def stackLoop : CC.Stmt := by run_tac stackPart 0
noncomputable def stackTail : CC.Stmt := by run_tac stackPart 1
''' +s[b:]
s=s.replace('noncomputable def control (binding','noncomputable def returnControl (binding',1)
a=s.index('theorem following_source')
s=s[:a]+'''noncomputable def control (binding : CC.Block) (k : CC.Cont) (memory : CC.Mem) : CC.Cont :=
  .Kseq stackTail (returnControl binding k memory)

'''+s[a:]
s=s.replace('.Kseq (.Ssequence update stackLoop) (control binding k memory)', '.Kseq (.Ssequence update (.Ssequence stackLoop stackTail)) (returnControl binding k memory)')
s=s.replace('(.Kseq stackLoop (control binding k memory))','(.Kseq (.Ssequence stackLoop stackTail) (returnControl binding k memory))')
p.write_text(s)
p=f/'X86ProducerPushRspExecute.lean';s=p.read_text()
s=s.replace('InternalRun ge 2','InternalRun ge 3',1)
s=s.replace('(.Kseq X86ProducerPushRspSource.stackLoop k)','(.Kseq (.Ssequence X86ProducerPushRspSource.stackLoop X86ProducerPushRspSource.stackTail) k)')
s=s.replace('(.State handler X86ProducerPushRspSource.stackLoop k e le after)',
 '(.State handler X86ProducerPushRspSource.stackLoop (.Kseq X86ProducerPushRspSource.stackTail k) e le after)')
s=s.replace('(.step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _))',
 '(.step trivial (CC.doStep_sound ge _ _ _ rfl)\n      (.step trivial (CC.doStep_sound ge _ _ _ rfl) (.refl _)))',1)
s=s.replace('InternalRun ge 13','InternalRun ge 14')
s=s.replace('(.Kseq X86ProducerPushRspSource.stackLoop (X86ProducerPushRspSource.control ready.entry.block bodyCont ready.after))',
 '(.Kseq (.Ssequence X86ProducerPushRspSource.stackLoop X86ProducerPushRspSource.stackTail)\n      (X86ProducerPushRspSource.returnControl ready.entry.block bodyCont ready.after))')
s=s.replace('(X86ProducerPushRspSource.control ready.entry.block bodyCont ready.after) (allocation ready.after).2 after ready.gprs.block',
 '(X86ProducerPushRspSource.returnControl ready.entry.block bodyCont ready.after) (allocation ready.after).2 after ready.gprs.block')
p.write_text(s)
