target datalayout = "e-m:e-p:64:64-i64:64-i128:128-n32:64-S128"
target triple = "bpf"

define i32 @constant_ctx(ptr %ctx) section "tracepoint/test" {
  %bits = ptrtoint ptr %ctx to i64
  %addr = add i64 %bits, 30
  %ptr = inttoptr i64 %addr to ptr
  %field = load volatile i16, ptr %ptr
  %ret = zext i16 %field to i32
  ret i32 %ret
}

define i32 @variable_ctx(ptr %ctx, i64 %offset) section "tracepoint/test" {
  %bits = ptrtoint ptr %ctx to i64
  %addr = add i64 %bits, %offset
  %ptr = inttoptr i64 %addr to ptr
  %field = load volatile i16, ptr %ptr
  %ret = zext i16 %field to i32
  ret i32 %ret
}

define i64 @scalar_cycle(i32 %input, i32 %next) {
entry:
  %wide = zext i32 %input to i64
  %initial = inttoptr i64 %wide to ptr
  br label %loop
loop:
  %p = phi ptr [ %initial, %entry ], [ %again, %guard ]
  %bits = ptrtoint ptr %p to i64
  %word = and i64 %bits, 4294967295
  %good = icmp ult i64 %word, 10
  br i1 %good, label %body, label %exit
body:
  %carried = phi ptr [ %p, %loop ]
  %result = ptrtoint ptr %carried to i64
  %more = icmp eq i32 %next, 0
  br i1 %more, label %guard, label %exit
guard:
  %wide_next = zext i32 %next to i64
  %again = inttoptr i64 %wide_next to ptr
  br label %loop
exit:
  %out = phi i64 [ 0, %loop ], [ %result, %body ]
  ret i64 %out
}

define i64 @pointer_cycle(ptr %input, i32 %next) {
entry:
  br label %loop
loop:
  %p = phi ptr [ %input, %entry ], [ %again, %guard ]
  %bits = ptrtoint ptr %p to i64
  %word = and i64 %bits, 4294967295
  %good = icmp ult i64 %word, 10
  br i1 %good, label %body, label %exit
body:
  %carried = phi ptr [ %p, %loop ]
  %result = ptrtoint ptr %carried to i64
  %more = icmp eq i32 %next, 0
  br i1 %more, label %guard, label %exit
guard:
  %wide_next = zext i32 %next to i64
  %again = inttoptr i64 %wide_next to ptr
  br label %loop
exit:
  %out = phi i64 [ 0, %loop ], [ %result, %body ]
  ret i64 %out
}
