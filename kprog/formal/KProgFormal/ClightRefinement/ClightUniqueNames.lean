import CCLib.Maps
import CCLib.Clight

namespace KProgFormal.ClightRefinement.ClightUniqueNames

/-- Pure identifier-trie decision used only to discharge source-name uniqueness. -/
def check : List CC.Ident → CC.PTree Unit → Bool
  | [], _ => true
  | name :: rest, seen =>
    match seen.get name with
    | none => check rest (seen.set name ())
    | some _ => false

/-- A successful trie decision proves ordinary list uniqueness and freshness
against every identifier already present in the input trie. -/
theorem sound (names : List CC.Ident) (seen : CC.PTree Unit) (accepted : check names seen = true) :
    names.Nodup ∧ ∀ name ∈ names,seen.get name = none := by
  induction names generalizing seen with
  | nil => exact ⟨List.nodup_nil,by simp⟩
  | cons a rest ih =>
    cases lookup : seen.get a with
    | some value =>
      simp only [check,lookup] at accepted
      cases accepted
    | none =>
      have later : check rest (seen.set a ()) = true := by simpa only [check,lookup] using accepted
      have facts := ih (seen.set a ()) later
      have absent : a ∉ rest := by
        intro member
        have impossible := facts.2 a member
        simp only [CC.PTree.gss] at impossible
        cases impossible
      refine ⟨List.nodup_cons.mpr ⟨absent,facts.1⟩,?_⟩
      intro b member
      rcases List.mem_cons.mp member with same | inside
      · subst b
        exact lookup
      · have fresh := facts.2 b inside
        by_cases same : b = a
        · subst b
          exact False.elim (absent inside)
        · simpa only [CC.PTree.gso a b () seen (Ne.symm same)] using fresh

/-- State-producing form of the same pure identifier-trie decision. -/
def advance : List CC.Ident → CC.PTree Unit → Option (CC.PTree Unit)
  | [], seen => some seen
  | name :: rest, seen =>
    match seen.get name with
    | none => advance rest (seen.set name ())
    | some _ => none

theorem check_advance (names : List CC.Ident) (seen : CC.PTree Unit) :
    check names seen = (advance names seen).isSome := by
  induction names generalizing seen with
  | nil => rfl
  | cons name rest ih =>
    cases lookup : seen.get name
    · simpa only [check,advance,lookup] using ih (seen.set name ())
    · simp only [check,advance,lookup];rfl

theorem advance_append (xs ys : List CC.Ident) (seen : CC.PTree Unit) :
    advance (xs ++ ys) seen = (advance xs seen).bind (advance ys) := by
  induction xs generalizing seen with
  | nil => rfl
  | cons name rest ih =>
    cases lookup : seen.get name
    · simpa only [List.cons_append,advance,lookup] using ih (seen.set name ())
    · simp only [List.cons_append,advance,lookup];rfl

end KProgFormal.ClightRefinement.ClightUniqueNames
