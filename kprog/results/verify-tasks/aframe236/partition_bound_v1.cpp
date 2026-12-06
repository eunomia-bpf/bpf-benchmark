#include "llvm/CodeGen/MachineFunctionPass.h"
#include "llvm/CodeGen/MachineFrameInfo.h"
#include "llvm/CodeGen/LiveIntervals.h"
#include "llvm/CodeGen/MachineRegisterInfo.h"
#include "llvm/CodeGen/TargetRegisterInfo.h"
#include <map>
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
  auto &LI=getAnalysis<LiveIntervals>(); auto &MRI=MF.getRegInfo();
  auto *TRI=MF.getSubtarget().getRegisterInfo();
  struct Event { int64_t bytes=0,count=0; };
  std::map<SlotIndex,Event> Events;
  for (unsigned R=0;R<MRI.getNumVirtRegs();++R) {
   Register Reg=Register::index2VirtReg(R);
   if (!LI.hasInterval(Reg)) continue;
   auto Size=TRI->getSpillSize(*MRI.getRegClass(Reg));
   for (auto &S:LI.getInterval(Reg).segments) {
    auto Start=S.start, End=S.end;
    Events[Start].bytes+=Size;Events[Start].count++;
    Events[End].bytes-=Size;Events[End].count--;
   }
  }
  int64_t Bytes=0,Count=0,Max=0,MaxCount=0;SlotIndex At;
  for (auto &[Index,E]:Events) { Bytes+=E.bytes;Count+=E.count;
   if(Bytes>Max){Max=Bytes;MaxCount=Count;At=Index;}
  }
  outs()<<"function="<<MF.getName()<<" max_live_vreg_bytes="<<Max
        <<" live_vregs="<<MaxCount<<" slot_index="<<At
        <<" generous_register_capacity_bytes=80 spill_lower_bound_bytes="<<std::max(int64_t(0),Max-80)<<"\n";
  for (auto &B:MF) for (auto &I:B) if(!I.isDebugInstr()&&LI.getInstructionIndex(I).getBaseIndex()==At.getBaseIndex()) {
   outs()<<"witness_block="<<B.getNumber()<<" ir_block="<<B.getBasicBlock()->getName()<<" machine_opcode="<<I.getOpcode()<<"\n";
  }
  outs().flush(); return false;
 }
 void getAnalysisUsage(AnalysisUsage &AU) const override {AU.setPreservesAll();AU.addRequired<LiveIntervals>();MachineFunctionPass::getAnalysisUsage(AU);}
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
