import KProgFormal.ClightRefinement.X86ProducerInputReturn
import KProgFormal.ClightRefinement.X86ProducerGprLayout
open KProgFormal.ClightRefinement
example : True := by
 run_tac do
   let source ← Lean.Elab.Term.elabTerm (← `(X86ProducerInputReturn.following)) none
   let node ← Lean.Meta.withTransparency .all (Lean.Meta.whnf source)
   unless node.isAppOfArity ``CC.Stmt.Ssequence 2 do throwError "expected following sequence"
   Lean.logInfo (← Lean.PrettyPrinter.ppExpr node.getAppArgs[0]!)
 trivial
