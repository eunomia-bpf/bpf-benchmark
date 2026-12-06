#include "llvm/IRReader/IRReader.h"
#include "llvm/InitializePasses.h"
#include "llvm/PassRegistry.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/LegacyPassManager.h"
#include "llvm/IR/Dominators.h"
#include "llvm/Analysis/MemorySSA.h"
#include "llvm/Analysis/BasicAliasAnalysis.h"
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/Transforms/Utils/CodeExtractor.h"
#include "llvm/ADT/SetVector.h"
#include "llvm/Support/SourceMgr.h"
#include <map>
#include <set>
using namespace llvm;
struct Trace : FunctionPass {
 static char ID; Trace():FunctionPass(ID){}
 bool runOnFunction(Function &F) override {
  if(F.isDeclaration())return false;
  BasicBlock *Entry=nullptr,*Exit=nullptr;
  for(auto &B:F){if(B.getName().starts_with("arm64_l_4cd8"))Entry=&B;if(B.getName().starts_with("arm64_l_4f2c"))Exit=&B;}
  if(!Entry||!Exit)return false;
  auto &MSSA=getAnalysis<MemorySSAWrapperPass>().getMSSA();
  auto &DT=getAnalysis<DominatorTreeWrapperPass>().getDomTree();
  SetVector<BasicBlock*> Blocks;Blocks.insert(Entry);
  for(unsigned I=0;I<Blocks.size();++I)for(auto *S:successors(Blocks[I]))if(S!=Exit&&DT.dominates(Entry,S))Blocks.insert(S);
  CodeExtractor CE(Blocks.getArrayRef(),&DT,false);SetVector<Value*> In,Out,A;CE.findInputsOutputs(In,Out,A);
  MemoryAccess *AtEntry=MSSA.getMemoryAccess(Entry);
  if(!AtEntry)for(auto &I:*Entry)if(auto *MA=dyn_cast_or_null<MemoryUseOrDef>(MSSA.getMemoryAccess(&I))){AtEntry=MA->getDefiningAccess();break;}
  unsigned Stable=0;
  using Key=std::tuple<Value*,int64_t,Type*,MemoryAccess*>;
  std::map<Key,unsigned> Keys; unsigned Loads=0;std::set<MemoryAccess*> Witnesses;
  for(auto *V:In)if(auto *L=dyn_cast<LoadInst>(V)){
   ++Loads;int64_t Offset=0;auto *Base=GetPointerBaseWithConstantOffset(L->getPointerOperand(),Offset,F.getParent()->getDataLayout());
   auto *Version=MSSA.getWalker()->getClobberingMemoryAccess(L);
   MemoryAccess *Boundary=AtEntry?MSSA.getWalker()->getClobberingMemoryAccess(AtEntry,MemoryLocation::get(L)):nullptr;
   bool Same=Boundary==Version;Stable+=Same;
   unsigned BID=0;if(auto *D=dyn_cast_or_null<MemoryDef>(Boundary))BID=D->getID();if(auto *P=dyn_cast_or_null<MemoryPhi>(Boundary))BID=P->getID();
   unsigned ID=0;if(auto *D=dyn_cast<MemoryDef>(Version))ID=D->getID();if(auto *P=dyn_cast<MemoryPhi>(Version))ID=P->getID();
   auto [It,New]=Keys.emplace(Key{Base,Offset,L->getType(),Version},Keys.size());
   if(Boundary && Witnesses.insert(Boundary).second)if(auto *D=dyn_cast<MemoryDef>(Boundary))if(auto *S=dyn_cast<StoreInst>(D->getMemoryInst())){
    SmallVector<Value*,32> Work{S->getPointerOperand()};SmallPtrSet<Value*,32> Seen;
    for(unsigned N=0;N<Work.size()&&N<32;++N){auto *V=Work[N];if(!Seen.insert(V).second)continue;outs()<<"witness_pointer=";V->printAsOperand(outs(),false);
     if(auto *I=dyn_cast<Instruction>(V)){outs()<<" opcode="<<I->getOpcodeName()<<" block="<<I->getParent()->getName();for(auto &O:I->operands())if(O->getType()->isPointerTy())Work.push_back(O);}
     outs()<<"\n";
    }
   }
   outs()<<"source_clobber_block="<<Version->getBlock()->getName()<<" boundary_clobber_block="<<(Boundary?Boundary->getBlock()->getName():StringRef("none"))<<" boundary_kind="<<(isa_and_nonnull<MemoryPhi>(Boundary)?"phi":"def")<<" ";
   if(auto *D=dyn_cast<MemoryDef>(Version))if(auto *I=D->getMemoryInst())outs()<<"source_clobber_opcode="<<I->getOpcodeName()<<" ";
   if(auto *D=dyn_cast_or_null<MemoryDef>(Boundary))if(auto *I=D->getMemoryInst())outs()<<"boundary_clobber_opcode="<<I->getOpcodeName()<<" ";
   if(auto *D=dyn_cast_or_null<MemoryDef>(Boundary))if(auto *S=dyn_cast<StoreInst>(D->getMemoryInst())){int64_t Off=0;auto *Root=GetPointerBaseWithConstantOffset(S->getPointerOperand(),Off,F.getParent()->getDataLayout());outs()<<"boundary_store_type="<<*S->getValueOperand()->getType()<<" boundary_store_base=";Root->printAsOperand(outs(),false);outs()<<" boundary_store_offset="<<Off<<" ";}
   outs()<<"load="<<L->getName()<<" block="<<L->getParent()->getName()<<" base=";Base->printAsOperand(outs(),false);
   outs()<<" offset="<<Offset<<" memory_version="<<ID<<" version_kind="<<(isa<MemoryPhi>(Version)?"phi":(MSSA.isLiveOnEntryDef(Version)?"entry":"def"))<<" boundary_version="<<BID<<" stable_at_boundary="<<Same<<" snapshot="<<It->second<<" first="<<New<<"\n";
  }
  outs()<<"summary loaded_inputs="<<Loads<<" distinct_memory_snapshots="<<Keys.size()<<" stable_at_boundary="<<Stable<<" duplicates="<<(Loads-Keys.size())<<"\n";
  return false;
 }
 void getAnalysisUsage(AnalysisUsage &AU)const override{AU.setPreservesAll();AU.addRequired<MemorySSAWrapperPass>();AU.addRequired<DominatorTreeWrapperPass>();}
};char Trace::ID;
int main(int argc,char**argv){auto &Registry=*PassRegistry::getPassRegistry();initializeCore(Registry);initializeAnalysis(Registry);initializeScalarOpts(Registry);LLVMContext C;SMDiagnostic E;auto M=parseIRFile(argv[1],E,C);if(!M)return 1;legacy::PassManager PM;PM.add(createBasicAAWrapperPass());PM.add(new Trace());PM.run(*M);}
