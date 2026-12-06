from pathlib import Path
p=Path('/var/tmp/kprog-worktrees/kprog-aframe247/kprog/arm64/optimizer_region.cpp')
s=p.read_text();pos=s.index('// Select whole native instruction handlers')
code=r'''// Schedule private capture storage around the SSA definitions and uses it
// represents. The complete address graph is closed: only constant projections
// and direct memory accesses occur, apart from the single helper invocation.
// A field with one caller write and no other overlapping write is immutable
// during the call. Its stores can execute after their value definitions and
// its reads can execute in each use block, including predecessor edges of PHIs.
static void scheduleCaptures(Module &M) {
  unsigned Early = 0, Late = 0;
  const auto &DL = M.getDataLayout();
  for (auto &F : M) {
    if (!F.getName().contains(".native_region") || F.arg_size() != 1 || !F.hasOneUse()) continue;
    auto *Call = dyn_cast<CallInst>(*F.user_begin());
    if (!Call || Call->getCalledFunction() != &F || Call->arg_size() != 1) continue;
    auto *State = dyn_cast<AllocaInst>(Call->getArgOperand(0));
    if (!State || !State->isStaticAlloca() || State->isArrayAllocation()) continue;
    struct Access { Instruction *I; int64_t Offset; uint64_t Bytes; bool Caller; };
    SmallVector<Access, 32> Accesses;
    auto Collect = [&](Value *Root, bool Caller) {
      SmallVector<std::pair<Value *, int64_t>, 16> Work{{Root, 0}};
      SmallPtrSet<Value *, 32> Seen;
      for (unsigned N = 0; N < Work.size(); ++N) {
        auto [V, Offset] = Work[N];
        if (!Seen.insert(V).second) continue;
        for (auto *U : V->users()) {
          if (Caller && V == Root && U == Call) continue;
          if (auto *G = dyn_cast<GetElementPtrInst>(U)) {
            APInt Delta(DL.getIndexTypeSizeInBits(G->getType()), 0);
            if (G->getPointerOperand() != V || !G->accumulateConstantOffset(DL, Delta)) return false;
            Work.emplace_back(G, Offset + Delta.getSExtValue()); continue;
          }
          auto *L = dyn_cast<LoadInst>(U);
          auto *S = dyn_cast<StoreInst>(U);
          Type *T = nullptr;
          if (L && L->getPointerOperand() == V && !L->isVolatile() && !L->isAtomic()) T = L->getType();
          else if (S && S->getPointerOperand() == V && S->getValueOperand() != V &&
                   !S->isVolatile() && !S->isAtomic()) T = S->getValueOperand()->getType();
          else return false;
          auto Size = DL.getTypeStoreSize(T);
          if (Size.isScalable() || Offset < 0 ||
              uint64_t(Offset) + Size > DL.getTypeAllocSize(State->getAllocatedType())) return false;
          Accesses.push_back({cast<Instruction>(U), Offset, Size, Caller});
        }
      }
      return true;
    };
    if (!Collect(State, true) || !Collect(F.getArg(0), false)) continue;
    DominatorTree DT(*Call->getFunction());
    for (const auto &A : Accesses) {
      auto *Store = dyn_cast<StoreInst>(A.I);
      if (!A.Caller || !Store || !DT.dominates(Store, Call)) continue;
      bool Unique = true;
      for (const auto &B : Accesses) if (B.I != Store && isa<StoreInst>(B.I) &&
          A.Offset < B.Offset + int64_t(B.Bytes) && B.Offset < A.Offset + int64_t(A.Bytes)) Unique = false;
      if (!Unique) continue;
      // Caller reads would observe the earlier write on paths preceding its
      // original point; leave such fields at their original schedule.
      for (const auto &B : Accesses) if (B.Caller && isa<LoadInst>(B.I) &&
          A.Offset < B.Offset + int64_t(B.Bytes) && B.Offset < A.Offset + int64_t(A.Bytes)) Unique = false;
      if (!Unique) continue;
      Instruction *At = State->getNextNode();
      if (auto *Def = dyn_cast<Instruction>(Store->getValueOperand())) {
        if (Def->isTerminator()) continue;
        At = isa<PHINode>(Def) ? &*Def->getParent()->getFirstInsertionPt() : Def->getNextNode();
        if (!DT.dominates(State, At)) At = State->getNextNode();
      }
      IRBuilder<> Builder(At);
      auto *Address = Builder.CreateGEP(Builder.getInt8Ty(), State, Builder.getInt64(A.Offset));
      Store->setOperand(StoreInst::getPointerOperandIndex(), Address);
      Store->moveBefore(At); ++Early;
      for (const auto &B : Accesses) {
        auto *Load = dyn_cast<LoadInst>(B.I);
        if (B.Caller || !Load || B.Offset != A.Offset || B.Bytes != A.Bytes ||
            Load->getParent() != &F.getEntryBlock()) continue;
        SmallVector<Use *, 16> Uses;
        for (auto &U : Load->uses()) Uses.push_back(&U);
        DenseMap<BasicBlock *, LoadInst *> Reads;
        for (auto *U : Uses) {
          auto *User = cast<Instruction>(U->getUser());
          BasicBlock *Block = User->getParent();
          if (auto *Phi = dyn_cast<PHINode>(User)) Block = Phi->getIncomingBlock(*U);
          if (Block == &F.getEntryBlock()) continue;
          if (!Reads.count(Block)) {
            IRBuilder<> Read(&*Block->getFirstInsertionPt());
            auto *Address = Read.CreateGEP(Read.getInt8Ty(), F.getArg(0), Read.getInt64(B.Offset));
            auto *Clone = Read.CreateLoad(Load->getType(), Address);
            Clone->setAlignment(Load->getAlign());
            Clone->setDebugLoc(Load->getDebugLoc()); Reads[Block] = Clone;
          }
          U->set(Reads[Block]); ++Late;
        }
        // Keep this instruction until all access records have been visited.
      }
    }
  }
  errs() << "early capture stores=" << Early << " late capture uses=" << Late << "\n";
}

'''
s=s[:pos]+code+s[pos:]
pos=s.index('  if (argc == 5 && StringRef(argv[3]) == "--snapshots")')
s=s[:pos]+'''  if (argc == 5 && StringRef(argv[3]) == "--schedule") {
    scheduleCaptures(*M);
    if (verifyModule(*M, &errs())) return 5;
    std::error_code EC; raw_fd_ostream OS(argv[2], EC);
    if (EC) return 2;
    WriteBitcodeToFile(*M, OS); return 0;
  }
'''+s[pos:];p.write_text(s)
