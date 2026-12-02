import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkVariables

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink

open Arm64CiliumCallerUnit

theorem disjoint_of_numbers (xs ys : List CC.Ident)
    (h : (xs.map CC.Positive.toNat).all
      (fun x => (ys.map CC.Positive.toNat).all (fun y => decide (x ≠ y))) = true) :
    CC.listDisjoint xs ys := by
  intro x hx hy
  have a := List.mem_map_of_mem (f := CC.Positive.toNat) hx
  have b := List.mem_map_of_mem (f := CC.Positive.toNat) hy
  have impossible := List.all_eq_true.mp (List.all_eq_true.mp h _ a) _ b
  exact (of_decide_eq_true impossible) rfl

theorem vars_norepet : CC.listNorepet (CC.varNames procedure.fn_vars) := variables_norepet

theorem params_norepet : CC.listNorepet (CC.varNames procedure.fn_params) := by
  decide +kernel

theorem disjoint_append (a b c : List CC.Ident) :
    CC.listDisjoint a (b ++ c) ↔ CC.listDisjoint a b ∧ CC.listDisjoint a c := by
  simp only [CC.listDisjoint,List.mem_append,not_or]
  constructor
  · intro h
    exact ⟨fun id hi => (h id hi).1,fun id hi => (h id hi).2⟩
  · intro h id hi
    exact ⟨h.1 id hi,h.2 id hi⟩


end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
