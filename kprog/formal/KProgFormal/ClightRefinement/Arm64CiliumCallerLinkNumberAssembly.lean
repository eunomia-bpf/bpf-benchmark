import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkNumbers12

set_option Elab.async false
set_option maxRecDepth 4096

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLink

noncomputable def variableNumbers : List Nat :=
  numberChunk0 ++ numberChunk1 ++ numberChunk2 ++ numberChunk3 ++ numberChunk4 ++ numberChunk5 ++ numberChunk6 ++ numberChunk7 ++ numberChunk8 ++ numberChunk9 ++ numberChunk10 ++ numberChunk11 ++ numberChunk12

/-- Reassemble exactly the original numeric name list from its checked slices. -/
theorem variable_numbers_source : variableNames.map CC.Positive.toNat = variableNumbers := by
  have peel (offset : Nat) (piece : List Nat)
      (h : ((variableNames.drop offset).take 64).map CC.Positive.toNat = piece) :
      (variableNames.drop offset).map CC.Positive.toNat =
        piece ++ (variableNames.drop (offset+64)).map CC.Positive.toNat := by
    calc
      (variableNames.drop offset).map CC.Positive.toNat =
          (((variableNames.drop offset).take 64) ++ (variableNames.drop offset).drop 64).map CC.Positive.toNat :=
        congrArg (List.map CC.Positive.toNat) (List.take_append_drop 64 (variableNames.drop offset)).symm
      _ = _ := by rw [List.map_append,h,List.drop_drop]
  change (variableNames.drop 0).map CC.Positive.toNat = variableNumbers
  rw [peel 0 numberChunk0 number_chunk0_source, peel 64 numberChunk1 number_chunk1_source, peel 128 numberChunk2 number_chunk2_source, peel 192 numberChunk3 number_chunk3_source, peel 256 numberChunk4 number_chunk4_source, peel 320 numberChunk5 number_chunk5_source, peel 384 numberChunk6 number_chunk6_source, peel 448 numberChunk7 number_chunk7_source, peel 512 numberChunk8 number_chunk8_source, peel 576 numberChunk9 number_chunk9_source, peel 640 numberChunk10 number_chunk10_source, peel 704 numberChunk11 number_chunk11_source, peel 768 numberChunk12 number_chunk12_source]
  rfl

end KProgFormal.ClightRefinement.Arm64CiliumCallerLink
