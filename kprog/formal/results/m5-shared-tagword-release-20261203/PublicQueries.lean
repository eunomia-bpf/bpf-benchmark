import KProgFormal.ClightRefinement.X86ReleaseOuterCacheFrame
import KProgFormal.ClightRefinement.X86CallFrameComplete
import KProgFormal.ClightRefinement.X86CallFrameClear
import KProgFormal.ClightRefinement.X86CallFrameClearWord
open KProgFormal.ClightRefinement.X86CallFrameClearWord
#print axioms source
#print axioms load_source
#print axioms store_source
#print axioms clearPointer_source
#print axioms load_step
#print axioms store_step
#print axioms clearPointer_step
#print axioms copyWord_step
#print axioms maskWord_step
#print axioms insertZero_step
#print axioms tagword_offset
#print axioms pointer_offset
#print axioms values_offset
#print axioms pointer_offset_exact
#print axioms readWordPointer_step
#print axioms writeWordPointer_step
#print axioms readPointer_step
#print axioms stable_temps
#print axioms execute_stores
#print axioms KProgFormal.ClightRefinement.X86CallFrameClear.execute
#print axioms KProgFormal.ClightRefinement.X86CallFrameClear.selected
#print axioms KProgFormal.ClightRefinement.X86CallFrameClear.stable_temps
#check KProgFormal.ClightRefinement.X86CallFrameComplete.body
#print axioms KProgFormal.ClightRefinement.X86CallFrameComplete.body
#check KProgFormal.ClightRefinement.X86CallFrameComplete.call
#print axioms KProgFormal.ClightRefinement.X86CallFrameComplete.call
#check KProgFormal.ClightRefinement.X86CallFrameComplete.from_site
#print axioms KProgFormal.ClightRefinement.X86CallFrameComplete.from_site
#check KProgFormal.ClightRefinement.X86CallFrameComplete.after_last
#print axioms KProgFormal.ClightRefinement.X86CallFrameComplete.after_last
#print axioms KProgFormal.ClightRefinement.X86ReleaseByteComplete.execute
#print axioms KProgFormal.ClightRefinement.X86ReleaseByteCompleteFrame.execute
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterComplete.from_first
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterComplete.execute
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterComplete.from_table
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterComplete.all_offsets
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterCacheFrame.from_first
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterCacheFrame.execute
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterCacheFrame.from_table
#print axioms KProgFormal.ClightRefinement.X86ReleaseOuterCacheFrame.all_offsets
