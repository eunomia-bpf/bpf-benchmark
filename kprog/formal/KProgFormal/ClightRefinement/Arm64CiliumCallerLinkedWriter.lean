import KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedInlineLink
import KProgFormal.ClightRefinement.Arm64CiliumCallerWriterGuard

set_option Elab.async false

namespace KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWriter
open Arm64CiliumCallerUnit
open Arm64CiliumCallerLink (procedure allocation LRLocal site token)
open Arm64CiliumCallerLinkedProgram (ge)

/-- Allocation rights, preserved to the CURRENT memory, supply SP's eager
read. Its value is unrestricted; no callback-purity or successful-reader
assumption is substituted for the actual local resource. -/
theorem sp_readable {m current : CC.Mem}
    (access : current.access = (allocation m).2.access) :
    ∃ block value, (allocation m).1.get ___a64_sp = some (block,CC.tlong) ∧
      CC.Mem.load .Mint64 current block 0 = some value := by
  obtain ⟨block,binding,live⟩ := Arm64CiliumCallerWriter.sp_local m
  have range : CC.Mem.rangePerm current block 0 8 .Cur .Readable = true := by
    apply CC.Mem.rangePerm_intro
    intro o lower upper
    have permission := CC.Mem.perm_implies
      (CC.Mem.rangePerm_perm _ _ _ _ _ _ live o lower upper)
      (by decide : CC.permOrder .Freeable .Readable = true)
    simpa only [CC.Mem.perm,access] using permission
  have readable : CC.Mem.validAccess current .Mint64 block 0 .Readable = true := by
    change (CC.Mem.rangePerm current block 0 8 .Cur .Readable && true) = true
    rw [range]
    rfl
  obtain ⟨value,read⟩ : ∃ value,CC.Mem.load .Mint64 current block 0 = some value := by
    simp only [CC.Mem.load,readable,ite_true]
    exact ⟨_,rfl⟩
  exact ⟨block,value,binding,read⟩

/-- In the actual linked environment the original LR store, eager SP read,
reg30/pointer/tag setup and real guards reach the original table stores.
The CURRENT pre-site memory may contain arbitrary values. This local path
preserves the same caller frame and writes LR token88, not physical PC bits.
Execution of the table stores and entry-to-site reachability remain open. -/
theorem advance {m before : CC.Mem} (lr : LRLocal m)
    (access : before.access = (allocation m).2.access)
    (le : CC.TempEnv) (k : CC.Cont) :
    ∃ after block value,
      InternalRun ge 35
        (.State procedure site k (allocation m).1 le before)
        (.State procedure Arm64CiliumCallerWriterGuard.tableWrites
          (.Kseq Arm64CiliumCallerWriterGuard.afterStores
            (Arm64CiliumCallerWriter.continuation (Arm64CiliumCallerWriter.outerContinuation k)))
          (allocation m).1
          (Arm64CiliumCallerWriterGuard.temps (le.set ___a64_write_old_sp value)) after) ∧
      CC.Mem.store .Mint64 before lr.block 0 (.Vlong token) = some after ∧
      CC.Mem.load .Mint64 after lr.block 0 = some (.Vlong token) ∧
      CC.Mem.load .Mint64 after block 0 = some value ∧
      FrameBelow m.nextblock before after ∧ after.access = before.access ∧
      after.nextblock = before.nextblock := by
  have live : CC.Mem.rangePerm before lr.block 0 8 .Cur .Freeable = true := by
    apply CC.Mem.rangePerm_intro
    intro o lower upper
    have permission := CC.Mem.rangePerm_perm _ _ _ _ _ _ lr.live o lower upper
    simpa only [CC.Mem.perm,access] using permission
  obtain ⟨after,first,stored,lrread,frame,kept,next⟩ :=
    Arm64CiliumCallerLinkedInlineLink.begin_link lr le k live
  obtain ⟨block,value,binding,read⟩ := sp_readable (kept.trans access)
  have start : InternalRun ge 4
      (.State procedure site k (allocation m).1 le before)
      (.State procedure Arm64CiliumCallerWriter.writer (Arm64CiliumCallerWriter.outerContinuation k)
        (allocation m).1 le after) := first
  have sp := Arm64CiliumCallerWriter.read_sp_in ge block value binding read le
    (Arm64CiliumCallerWriter.outerContinuation k)
  have setup := Arm64CiliumCallerWriterPrefix.execute_stored_in ge lr stored
    (le.set ___a64_write_old_sp value)
    (Arm64CiliumCallerWriter.continuation (Arm64CiliumCallerWriter.outerContinuation k))
  have guards := Arm64CiliumCallerWriterGuard.execute_in ge after (allocation m).1
    (le.set ___a64_write_old_sp value)
    (Arm64CiliumCallerWriter.continuation (Arm64CiliumCallerWriter.outerContinuation k))
  exact ⟨after,block,value,((start.trans sp).trans setup).trans guards,
    stored,lrread,read,frame,kept,next⟩

end KProgFormal.ClightRefinement.Arm64CiliumCallerLinkedWriter
