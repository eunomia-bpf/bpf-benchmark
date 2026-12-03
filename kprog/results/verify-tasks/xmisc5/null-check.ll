; Selected frontend excerpts for P 0x1df8 and 0x1e01.
  call void @llvm.dbg.label(metadata !2953), !dbg !9938
  %57401 = call i64 asm sideeffect "", "=r,0"(i64 184) #6, !dbg !9939, !srcloc !3497
  %57402 = and i64 %57401, 7, !dbg !9939
  %57403 = icmp eq i64 %57402, 0, !dbg !9939
  br i1 %57403, label %57404, label %57408, !dbg !9939

57404:                                            ; preds = %57391
  %57405 = lshr exact i64 %57401, 3, !dbg !9939
  %57406 = getelementptr inbounds [39 x i64], ptr @__x86_sim_stack_arena, i64 0, i64 %57405, !dbg !9939
  %57407 = load i64, ptr %57406, align 8, !dbg !9939, !tbaa !3195
  br label %57448, !dbg !9939

57408:                                            ; preds = %57391
  %57409 = getelementptr inbounds i8, ptr @__x86_sim_stack_arena, i64 %57401, !dbg !9939
  %57410 = load i8, ptr %57409, align 1, !dbg !9939, !tbaa !3195
  %57411 = zext i8 %57410 to i64, !dbg !9939
  %57412 = getelementptr i8, ptr @__x86_sim_stack_arena, i64 %57401, !dbg !9939

57448:                                            ; preds = %57408, %57404
  %57449 = phi i64 [ %57407, %57404 ], [ %57447, %57408 ], !dbg !9939
  %57450 = icmp ugt i64 %57401, -9223372036854775497, !dbg !9939
  br i1 %57450, label %57451, label %57453, !dbg !9939

57451:                                            ; preds = %57448
  %57452 = load volatile i64, ptr @kprog_unspecified_input, align 8, !dbg !9939, !tbaa !3138
  call void @llvm.dbg.value(metadata i64 %57452, metadata !3307, metadata !DIExpression()), !dbg !9940
  call void @llvm.dbg.value(metadata i8 8, metadata !3312, metadata !DIExpression()), !dbg !9940
  br label %57453, !dbg !9939

57453:                                            ; preds = %57448, %57451
  %57454 = phi i64 [ %57452, %57451 ], [ %57449, %57448 ], !dbg !9939
  %57455 = call i1 @llvm.bpf.passthrough.i1.i1(i32 59, i1 false), !dbg !9939
  %57456 = call i1 @llvm.bpf.passthrough.i1.i1(i32 60, i1 false), !dbg !9939
  %57457 = icmp eq i64 %57454, 0, !dbg !9939
  %57458 = select i1 %57456, i1 true, i1 %57457, !dbg !9942
  tail call void @llvm.dbg.value(metadata i8 0, metadata !490, metadata !DIExpression()), !dbg !3015
  call void @llvm.dbg.label(metadata !2954), !dbg !9943
  tail call void @llvm.dbg.value(metadata i1 %57458, metadata !491, metadata !DIExpression(DW_OP_LLVM_convert, 1, DW_ATE_unsigned, DW_OP_LLVM_convert, 32, DW_ATE_unsigned, DW_OP_stack_value)), !dbg !3015
  br i1 %57458, label %59554, label %57459, !dbg !9942

57459:                                            ; preds = %57453
  call void asm sideeffect "", "~{memory}"() #6, !dbg !9944, !srcloc !9945
  call void @llvm.dbg.label(metadata !2960), !dbg !9946
  br i1 %57381, label %57460, label %57462, !dbg !9947
