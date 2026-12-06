target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-pc-linux-gnu"
define i32 @f(i32 %x) {
entry: br label %arm64_l_a
arm64_l_a: %a = add i32 %x, 3
 br label %middle
dead: br label %middle
middle: %v = phi i32 [ %a, %arm64_l_a ], [ 99, %dead ]
 %y = mul i32 %v, 7
 br label %arm64_l_b
arm64_l_b: ret i32 %y
}
