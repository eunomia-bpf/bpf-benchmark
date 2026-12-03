  tail call void @llvm.dbg.value(metadata !DIArgList(i64 poison, i64 poison), metadata !490, metadata !DIExpression(DW_OP_LLVM_arg, 0, DW_OP_LLVM_arg, 1, DW_OP_shr, DW_OP_LLVM_convert, 64, DW_ATE_unsigned, DW_OP_LLVM_convert, 8, DW_ATE_unsigned, DW_OP_constu, 1, DW_OP_and, DW_OP_stack_value)), !dbg !3015
  %31951 = call i1 @llvm.bpf.passthrough.i1.i1(i32 42, i1 false), !dbg !6061
  br label %31952, !dbg !6061

31952:                                            ; preds = %31950, %31944
  %31953 = or i64 %31945, %31915, !dbg !6061
  tail call void @llvm.dbg.value(metadata !DIArgList(i64 %31915, i64 %31945), metadata !400, metadata !DIExpression(DW_OP_LLVM_arg, 0, DW_OP_LLVM_arg, 1, DW_OP_or, DW_OP_stack_value, DW_OP_LLVM_fragment, 128, 64)), !dbg !3015
  tail call void @llvm.dbg.value(metadata i8 0, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 192, 8)), !dbg !3015
  call void @llvm.dbg.label(metadata !1576), !dbg !6062
  call void @llvm.dbg.value(metadata i64 %31953, metadata !3307, metadata !DIExpression(DW_OP_constu, 255, DW_OP_and, DW_OP_stack_value)), !dbg !6063
  call void @llvm.dbg.value(metadata i8 1, metadata !3312, metadata !DIExpression()), !dbg !6063
  %31954 = trunc i64 %31953 to i32, !dbg !6065
  %31955 = call i32 asm "", "=r,0"(i32 %31954) #5, !dbg !6065, !srcloc !3554
  %31956 = call i32 asm sideeffect "$0 = $0", "=w,0"(i32 %31955) #6, !dbg !6065, !srcloc !3555
  %31957 = zext i32 %31956 to i64, !dbg !6065
  tail call void @llvm.dbg.value(metadata i64 %31957, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 0, 64)), !dbg !3015
  tail call void @llvm.dbg.value(metadata i8 0, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 64, 8)), !dbg !3015
  call void @llvm.dbg.label(metadata !1577), !dbg !6066
  tail call void @llvm.dbg.value(metadata i64 %31957, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 0, 64)), !dbg !3015
  tail call void @llvm.dbg.value(metadata i8 0, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 64, 8)), !dbg !3015
  %31958 = shl nuw nsw i64 %31957, 2, !dbg !6067
  %31959 = add nuw nsw i64 %31958, 26, !dbg !6067
  %31960 = call i64 asm sideeffect "", "=r,0"(i64 %31959) #6, !dbg !6067, !srcloc !3346
  %31961 = add i64 %31960, %175, !dbg !6067
  %31962 = inttoptr i64 %31961 to ptr, !dbg !6067
  call void @llvm.dbg.value(metadata ptr %31962, metadata !3244, metadata !DIExpression()), !dbg !6070
  call void @llvm.dbg.value(metadata i8 4, metadata !3249, metadata !DIExpression()), !dbg !6070
  %31963 = call i64 asm sideeffect "$0 = *(u32 *)($1 + 0)", "=r,r,~{memory}"(ptr %31962) #6, !dbg !6072, !srcloc !3255
  call void @llvm.dbg.value(metadata i64 %31963, metadata !3250, metadata !DIExpression()), !dbg !6070
  %31964 = trunc i64 %31963 to i32, !dbg !6067
  %31965 = call i32 asm sideeffect "$0 = $0", "=w,0"(i32 %31964) #6, !dbg !6067, !srcloc !3257
  %31966 = zext i32 %31965 to i64, !dbg !6067
  tail call void @llvm.dbg.value(metadata i64 %31966, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 0, 64)), !dbg !3015
; P cmp instruction label and address
  br label %58236, !dbg !9982

58236:                                            ; preds = %58234, %58231
  %58237 = phi i8 [ 0, %58234 ], [ %58233, %58231 ], !dbg !9982
  %58238 = phi ptr [ %58235, %58234 ], [ %58229, %58231 ], !dbg !9982
  tail call void @llvm.dbg.value(metadata ptr %58238, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 128, 64)), !dbg !3015
  tail call void @llvm.dbg.value(metadata i8 %58237, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 192, 8)), !dbg !3015
  call void @llvm.dbg.label(metadata !2970), !dbg !9987
  %58239 = icmp eq i8 %58237, 0, !dbg !9988
  br i1 %58239, label %58240, label %58248, !dbg !9988

58240:                                            ; preds = %58236
  %58241 = ptrtoint ptr %58238 to i64, !dbg !9988
  %58242 = add i64 %58241, 4, !dbg !9988
  %58243 = icmp ult i64 %58242, 4096, !dbg !9988
  br i1 %58243, label %58835, label %58244, !dbg !9988

58244:                                            ; preds = %58240
  %58245 = load volatile i64, ptr @kprog_unspecified_input, align 8, !dbg !9988, !tbaa !3138
  %58257 = call i64 asm sideeffect "", "=r,0"(i64 %58256) #6, !dbg !9988, !srcloc !8054
  %58258 = call ptr asm sideeffect "$0 += $1", "=r,r,0"(i64 %58257, ptr inttoptr (i64 add (i64 ptrtoint (ptr @__x86_sim_stack_arena to i64), i64 312) to ptr)) #6, !dbg !9988, !srcloc !8055
  br label %58259, !dbg !9988

58259:                                            ; preds = %58255, %58252
  %58260 = phi ptr [ %58258, %58255 ], [ %58238, %58252 ], !dbg !9988
  %58261 = ptrtoint ptr %58260 to i64, !dbg !9988
  %58262 = add i64 %58253, %58261, !dbg !9988
  br i1 %58249, label %58263, label %58322, !dbg !9988

58263:                                            ; preds = %58259
  %58264 = ptrtoint ptr %58238 to i64, !dbg !9988
