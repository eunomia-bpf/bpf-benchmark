; ModuleID = '/workspaces/kprog-raw/xcensus6/offset-cases.bc'
source_filename = "/workspaces/kprog-raw/xcensus6/offset-cases.ll"
target triple = "bpf"

@arena = global [376 x i8] zeroinitializer
@other = global [376 x i8] zeroinitializer

define i64 @same(i64 %offset, i64 %induction) {
  %address = call ptr asm sideeffect "$0 += $1", "=r,r,0"(i64 %offset, ptr inttoptr (i64 add (i64 ptrtoint (ptr @arena to i64), i64 376) to ptr))
  %bits = ptrtoint ptr %address to i64
  %sum = add i64 %induction, %bits
  %1 = add i64 %offset, %induction
  ret i64 %1
}

define i64 @different(i64 %offset, i64 %induction) {
  %address = call ptr asm sideeffect "$0 += $1", "=r,r,0"(i64 %offset, ptr inttoptr (i64 add (i64 ptrtoint (ptr @arena to i64), i64 376) to ptr))
  %bits = ptrtoint ptr %address to i64
  %sum = add i64 %induction, %bits
  %pointer_difference = call i64 asm sideeffect "$0 -= $2", "=r,0,r"(i64 %sum, i64 add (i64 ptrtoint (ptr @other to i64), i64 376))
  ret i64 %pointer_difference
}

define i64 @different_template(i64 %offset, i64 %induction) {
  %address = call ptr asm sideeffect "$0 += $1", "=r,0,r"(i64 %offset, ptr inttoptr (i64 add (i64 ptrtoint (ptr @arena to i64), i64 376) to ptr))
  %bits = ptrtoint ptr %address to i64
  %sum = add i64 %induction, %bits
  %pointer_difference = call i64 asm sideeffect "$0 -= $2", "=r,0,r"(i64 %sum, i64 add (i64 ptrtoint (ptr @arena to i64), i64 376))
  ret i64 %pointer_difference
}
