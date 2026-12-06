#include "llvm/CodeGen/MachineFunctionPass.h"
#include "llvm/CodeGen/MachineFrameInfo.h"
#include "llvm/CodeGen/MachineModuleInfo.h"
#include "llvm/CodeGen/TargetPassConfig.h"
#include "llvm/IR/LegacyPassManager.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IRReader/IRReader.h"
#include "llvm/MC/TargetRegistry.h"
#include "llvm/Support/CommandLine.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/TargetSelect.h"
#include "llvm/Target/TargetMachine.h"
using namespace llvm;
namespace {
struct Frames : MachineFunctionPass {
 static char ID;
 Frames():MachineFunctionPass(ID){}
 bool runOnMachineFunction(MachineFunction &MF) override {
  auto &FI=MF.getFrameInfo(); uint64_t Bytes=0, Max=0, Count=0;
  for(int I=FI.getObjectIndexBegin();I<FI.getObjectIndexEnd();++I) {
   if(FI.isDeadObjectIndex(I)) continue;
   if (auto *A=FI.getObjectAllocation(I)) outs()<<"object="<<I<<" allocation="<<A->getName()<<" bytes="<<FI.getObjectSize(I)<<" offset="<<FI.getObjectOffset(I)<<"\n";
   else outs()<<"object="<<I<<" kind="<<(FI.isSpillSlotObjectIndex(I)?"spill":"other")<<" bytes="<<FI.getObjectSize(I)<<" offset="<<FI.getObjectOffset(I)<<"\n";
   ++Count; auto S=FI.getObjectSize(I); if(S>0) {Bytes+=S;Max=std::max(Max,uint64_t(S));}
  }
  outs()<<"function="<<MF.getName()<<" final_stack_bytes="<<FI.getStackSize()<<" frame_objects="<<Count<<" frame_object_bytes="<<Bytes<<" largest_object="<<Max<<"\n";
  outs().flush(); return false;
 }
 void getAnalysisUsage(AnalysisUsage &AU) const override {AU.setPreservesAll();MachineFunctionPass::getAnalysisUsage(AU);}
}; char Frames::ID;
}
static cl::opt<std::string> Input(cl::Positional,cl::Required,cl::desc("input bitcode"));
int main(int argc,char**argv) {
 InitializeAllTargetInfos(); InitializeAllTargets(); InitializeAllTargetMCs();
 cl::ParseCommandLineOptions(argc,argv);
 LLVMContext C; SMDiagnostic E; auto M=parseIRFile(Input,E,C);
 if(!M){E.print(argv[0],errs());return 1;}
 std::string Error; auto *T=TargetRegistry::lookupTarget("bpf",Error);
 if(!T){errs()<<Error;return 2;}
 TargetOptions O;
 std::unique_ptr<TargetMachine> TM(T->createTargetMachine("bpf","v4","",O,std::nullopt,std::nullopt,CodeGenOptLevel::Default));
 auto *LTM=static_cast<LLVMTargetMachine*>(TM.get());
 M->setTargetTriple("bpf"); M->setDataLayout(TM->createDataLayout());
 legacy::PassManager PM; auto *PC=LTM->createPassConfig(PM);
 PM.add(PC);PM.add(new MachineModuleInfoWrapperPass(LTM));
 if(PC->addISelPasses())return 3;
 PC->addMachinePasses();PC->setInitialized();PM.add(new Frames());
 PM.run(*M);return 0;
}
