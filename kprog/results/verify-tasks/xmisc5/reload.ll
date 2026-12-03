  %58206 = or i64 %58201, %58205, !dbg !9982
  br label %58207, !dbg !9982

58207:                                            ; preds = %58167, %58163
  %58208 = phi i64 [ %58166, %58163 ], [ %58206, %58167 ], !dbg !9982
  %58209 = icmp ugt i64 %58160, -9223372036854775497, !dbg !9982
  br i1 %58209, label %58210, label %58212, !dbg !9982

58210:                                            ; preds = %58207
  %58211 = load volatile i64, ptr @kprog_unspecified_input, align 8, !dbg !9982, !tbaa !3138
  call void @llvm.dbg.value(metadata i64 %58211, metadata !3307, metadata !DIExpression()), !dbg !9985
  call void @llvm.dbg.value(metadata i8 8, metadata !3312, metadata !DIExpression()), !dbg !9985
  br label %58212, !dbg !9982

58212:                                            ; preds = %58207, %58210
  %58213 = phi i64 [ %58211, %58210 ], [ %58208, %58207 ], !dbg !9982
  %58214 = load volatile i64, ptr %24, align 8, !dbg !9982, !tbaa !3138
  %58215 = and i64 %58214, 4026531840, !dbg !9982
  %58216 = icmp eq i64 %58215, 0, !dbg !9982
  br i1 %58216, label %58227, label %58217, !dbg !9982

58217:                                            ; preds = %58212
  %58218 = load volatile i64, ptr %24, align 8, !dbg !9982, !tbaa !3138
  %58219 = trunc i64 %58218 to i32, !dbg !9982
  %58220 = icmp ult i32 %58219, -1610612736, !dbg !9982
  br i1 %58220, label %58221, label %58227, !dbg !9982

58221:                                            ; preds = %58217
  %58222 = load volatile i64, ptr %24, align 8, !dbg !9982, !tbaa !3138
  %58223 = lshr i64 %58222, 28, !dbg !9982
  %58224 = trunc i64 %58223 to i8, !dbg !9982
  %58225 = and i8 %58224, 15, !dbg !9982
  %58226 = load volatile ptr, ptr %39, align 8, !dbg !9982, !tbaa !3053
  br label %58227, !dbg !9982

58227:                                            ; preds = %58212, %58217, %58221
  %58228 = phi i8 [ %58225, %58221 ], [ 0, %58217 ], [ 0, %58212 ], !dbg !9982
  %58229 = phi ptr [ %58226, %58221 ], [ null, %58217 ], [ null, %58212 ], !dbg !9982
  %58230 = icmp eq i8 %58228, 0, !dbg !9982
  br i1 %58230, label %58234, label %58231, !dbg !9982

58231:                                            ; preds = %58227
  %58232 = icmp eq i8 %58228, 9, !dbg !9982
  %58233 = select i1 %58232, i8 0, i8 %58228, !dbg !9982
  tail call void @llvm.dbg.value(metadata ptr %58229, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 128, 64)), !dbg !3015
  tail call void @llvm.dbg.value(metadata i8 %58233, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 192, 8)), !dbg !3015
  br label %58236, !dbg !9982

58234:                                            ; preds = %58227
  %58235 = inttoptr i64 %58213 to ptr, !dbg !9982
  tail call void @llvm.dbg.value(metadata ptr %58235, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 128, 64)), !dbg !3015
  tail call void @llvm.dbg.value(metadata i8 0, metadata !400, metadata !DIExpression(DW_OP_LLVM_fragment, 192, 8)), !dbg !3015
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
