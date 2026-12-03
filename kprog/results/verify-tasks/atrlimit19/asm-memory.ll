; ModuleID = '/workspaces/kprog-raw/atrlimit19/asm-memory.c'
source_filename = "/workspaces/kprog-raw/atrlimit19/asm-memory.c"
target datalayout = "e-m:e-p:64:64-i64:64-i128:128-n32:64-S128"
target triple = "bpf"

; Function Attrs: nounwind
define dso_local i64 @test(ptr noundef %0, ptr nocapture noundef %1) local_unnamed_addr #0 {
  store i64 11, ptr %1, align 8, !tbaa !3
  %3 = tail call ptr asm sideeffect "", "=r,0"(ptr %0) #1, !srcloc !7
  %4 = tail call i64 asm sideeffect "$0 = *(u64 *)($1 + 0)", "=r,r,*m"(ptr %3, ptr elementtype(i64) %3) #1, !srcloc !8
  %5 = load i64, ptr %1, align 8, !tbaa !3
  %6 = add i64 %5, %4
  ret i64 %6
}

; Function Attrs: nounwind
define dso_local i64 @pure(ptr noundef %0, ptr nocapture noundef %1) local_unnamed_addr #0 {
  store i64 11, ptr %1, align 8, !tbaa !3
  %3 = tail call ptr asm "", "=r,0"(ptr %0) #2, !srcloc !9
  %4 = tail call i64 asm sideeffect "$0 = *(u64 *)($1 + 0)", "=r,r,*m"(ptr %3, ptr elementtype(i64) %3) #1, !srcloc !10
  %5 = load i64, ptr %1, align 8, !tbaa !3
  %6 = add i64 %5, %4
  ret i64 %6
}

; Function Attrs: nounwind
define dso_local i64 @snapshot(ptr noundef %0, ptr nocapture noundef writeonly %1) local_unnamed_addr #0 {
  store i64 11, ptr %1, align 8, !tbaa !3
  %3 = tail call ptr asm sideeffect "", "=r,0"(ptr %0) #1, !srcloc !11
  %4 = tail call i64 asm sideeffect "$0 = *(u64 *)($1 + 0)", "=r,r,*m"(ptr %3, ptr elementtype(i64) %3) #1, !srcloc !12
  store i64 11, ptr %1, align 8, !tbaa !3
  %5 = add i64 %4, 11
  ret i64 %5
}

; Function Attrs: nounwind
define dso_local i64 @private_tag(ptr noundef %0) local_unnamed_addr #0 {
  %2 = tail call ptr asm sideeffect "", "=r,0"(ptr %0) #1, !srcloc !13
  %3 = tail call i64 asm sideeffect "$0 = *(u64 *)($1 + 0)", "=r,r,*m"(ptr %2, ptr elementtype(i64) %2) #1, !srcloc !14
  %4 = add i64 %3, 11
  ret i64 %4
}

attributes #0 = { nounwind "frame-pointer"="all" "no-trapping-math"="true" "stack-protector-buffer-size"="8" }
attributes #1 = { nounwind }
attributes #2 = { nounwind memory(none) }

!llvm.module.flags = !{!0, !1}
!llvm.ident = !{!2}

!0 = !{i32 1, !"wchar_size", i32 4}
!1 = !{i32 7, !"frame-pointer", i32 2}
!2 = !{!"Ubuntu clang version 18.1.3 (1ubuntu1)"}
!3 = !{!4, !4, i64 0}
!4 = !{!"long", !5, i64 0}
!5 = !{!"omnipotent char", !6, i64 0}
!6 = !{!"Simple C/C++ TBAA"}
!7 = !{i64 85}
!8 = !{i64 132}
!9 = !{i64 278}
!10 = !{i64 325}
!11 = !{i64 511}
!12 = !{i64 558}
!13 = !{i64 744}
!14 = !{i64 791}
