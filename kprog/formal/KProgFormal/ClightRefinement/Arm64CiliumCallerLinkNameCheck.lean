import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkSeen12
import KProgFormal.ClightRefinement.ClightUniqueNameSlices

set_option Elab.async false
set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink

/-- The complete original name decision follows from the exact source checkpoints. -/
theorem variable_keys_checked : ClightUniqueNames.check variableKeys CC.PTree.empty = true := by
  have finish : ClightUniqueNames.advance (variableKeys.drop 832) seen12 = some seen12 := rfl
  have part12 := ClightUniqueNames.advance_slice variableKeys 768 64
    seen11 seen12 seen12 seen12_source finish
  have part11 := ClightUniqueNames.advance_slice variableKeys 704 64
    seen10 seen11 seen12 seen11_source part12
  have part10 := ClightUniqueNames.advance_slice variableKeys 640 64
    seen9 seen10 seen12 seen10_source part11
  have part9 := ClightUniqueNames.advance_slice variableKeys 576 64
    seen8 seen9 seen12 seen9_source part10
  have part8 := ClightUniqueNames.advance_slice variableKeys 512 64
    seen7 seen8 seen12 seen8_source part9
  have part7 := ClightUniqueNames.advance_slice variableKeys 448 64
    seen6 seen7 seen12 seen7_source part8
  have part6 := ClightUniqueNames.advance_slice variableKeys 384 64
    seen5 seen6 seen12 seen6_source part7
  have part5 := ClightUniqueNames.advance_slice variableKeys 320 64
    seen4 seen5 seen12 seen5_source part6
  have part4 := ClightUniqueNames.advance_slice variableKeys 256 64
    seen3 seen4 seen12 seen4_source part5
  have part3 := ClightUniqueNames.advance_slice variableKeys 192 64
    seen2 seen3 seen12 seen3_source part4
  have part2 := ClightUniqueNames.advance_slice variableKeys 128 64
    seen1 seen2 seen12 seen2_source part3
  have part1 := ClightUniqueNames.advance_slice variableKeys 64 64
    seen0 seen1 seen12 seen1_source part2
  have part0 := ClightUniqueNames.advance_slice variableKeys 0 64
    CC.PTree.empty seen0 seen12 seen0_source part1
  have complete : ClightUniqueNames.advance variableKeys CC.PTree.empty = some seen12 := part0
  exact (ClightUniqueNames.check_advance variableKeys CC.PTree.empty).trans
    (congrArg Option.isSome complete)

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
