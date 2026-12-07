#define main frame_measure_main
#include "/workspaces/kprog-raw/aframe230/measure_final_frames.cpp"
#undef main
#include "llvm/ADT/BitVector.h"
#include "llvm/CodeGen/MachineInstr.h"
#include "llvm/CodeGen/TargetOpcodes.h"
#include <numeric>
struct Groups:MachineFunctionPass{static char ID;Groups():MachineFunctionPass(ID){}
bool runOnMachineFunction(MachineFunction &F) override {
 auto &FI=F.getFrameInfo(); unsigned N=FI.getObjectIndexEnd();
 if(!N)return false;
 auto marker=[](const MachineInstr &I){return I.getOpcode()==TargetOpcode::LIFETIME_START||I.getOpcode()==TargetOpcode::LIFETIME_END;};
 BitVector Unmarked(N,true); for(auto &B:F)for(auto &I:B)if(marker(I))for(auto &O:I.operands())if(O.isFI()&&O.getIndex()>=0)Unmarked.reset(O.getIndex());
 auto transfer=[&](MachineInstr &I,BitVector &S){if(!marker(I))return;for(auto &O:I.operands())if(O.isFI()&&O.getIndex()>=0){if(I.getOpcode()==TargetOpcode::LIFETIME_START)S.set(O.getIndex());else S.reset(O.getIndex());}};
 DenseMap<MachineBasicBlock*,BitVector> Ins,Outs;
 for(auto &B:F){Ins[&B]=BitVector(N);Outs[&B]=BitVector(N);}
 bool Changed=true;unsigned Iter=0;
 while(Changed){Changed=false;++Iter;for(auto &B:F){BitVector In=Unmarked;for(auto *P:B.predecessors())In|=Outs[P];auto Out=In;for(auto &I:B)transfer(I,Out);if(In!=Ins[&B]||Out!=Outs[&B]){Ins[&B]=In;Outs[&B]=Out;Changed=true;}}}
 std::vector<BitVector> Conflict(N,BitVector(N));
 auto observe=[&](const BitVector &S){for(int J=S.find_first();J>=0;J=S.find_next(J))Conflict[J]|=S;};
 for(auto &B:F){auto S=Ins[&B];observe(S);for(auto &I:B)if(marker(I)){transfer(I,S);observe(S);}}
 std::vector<unsigned> Order(N);std::iota(Order.begin(),Order.end(),0);llvm::stable_sort(Order,[&](unsigned A,unsigned B){return FI.getObjectSize(A)>FI.getObjectSize(B);});
 std::vector<BitVector> Members(N,BitVector(N)),AllConflict=Conflict;BitVector Dead(N);for(unsigned J=0;J<N;++J)Members[J].set(J);
 for(unsigned i=0;i<N;++i){unsigned A=Order[i];if(Dead[A])continue;for(unsigned j=i+1;j<N;++j){unsigned B=Order[j];if(Dead[B]||FI.getStackID(A)!=FI.getStackID(B))continue;if(!AllConflict[A].anyCommon(Members[B])){Members[A]|=Members[B];AllConflict[A]|=AllConflict[B];Dead.set(B);}}}
 auto name=[&](unsigned J)->StringRef{auto *A=FI.getObjectAllocation(J);return A?A->getName():StringRef("unnamed");};
 auto wanted=[&](unsigned J){return name(J)=="__a64_memory_value3591907.i"||name(J)=="___it3591115.i"||name(J)=="__a64_stack_pointer_1"||name(J)=="__a64_stack_pointer_2"||name(J)=="__a64_stack_pointer_10"||name(J)=="__a64_stack_pointer_12";};
 outs()<<"function="<<F.getName()<<" objects="<<N<<" iterations="<<Iter<<" model_groups="<<N-Dead.count()<<"\n";
 for(unsigned A=0;A<N;++A)if(!Dead[A]){bool W=false;for(int J=Members[A].find_first();J>=0;J=Members[A].find_next(J))W|=wanted(J);if(W){outs()<<"group="<<A<<" bytes="<<FI.getObjectSize(A)<<" members=";for(int J=Members[A].find_first();J>=0;J=Members[A].find_next(J))outs()<<J<<":"<<name(J)<<",";outs()<<"\n";}}
 // Identify the first content overlap between each target cell's modeled groups.
 for(unsigned X=0;X<N;++X)if(wanted(X))for(unsigned Y=0;Y<X;++Y)if(wanted(Y)&&!Conflict[X].test(Y)){
 unsigned A=0,B=0;for(unsigned J=0;J<N;++J)if(!Dead[J]){if(Members[J].test(X))A=J;if(Members[J].test(Y))B=J;}
 unsigned P=N,Q=N;for(int J=Members[A].find_first();J>=0&&P==N;J=Members[A].find_next(J))for(int K=Members[B].find_first();K>=0;K=Members[B].find_next(K))if(Conflict[J].test(K)){P=J;Q=K;break;}
 outs()<<"disjoint="<<name(X)<<","<<name(Y)<<" groups="<<A<<","<<B;
 if(P<N){bool Found=false;for(auto &BB:F){auto S=Ins[&BB];unsigned Index=0;for(auto &I:BB){transfer(I,S);if(S.test(P)&&S.test(Q)){outs()<<" blocker="<<name(P)<<","<<name(Q)<<" machine_block="<<BB.getNumber()<<" ir_block="<<BB.getName()<<" local_instruction="<<Index<<" opcode="<<I.getOpcode();Found=true;break;}++Index;}if(Found)break;}}
 outs()<<"\n";
 }
 return false;
}
void getAnalysisUsage(AnalysisUsage &A)const override{A.setPreservesAll();MachineFunctionPass::getAnalysisUsage(A);}};char Groups::ID;
int main(int argc,char **argv){InitializeAllTargetInfos();InitializeAllTargets();InitializeAllTargetMCs();cl::ParseCommandLineOptions(argc,argv);LLVMContext C;SMDiagnostic E;auto M=parseIRFile(Input,E,C);if(!M)return 2;std::string Error;auto *T=TargetRegistry::lookupTarget("bpf",Error);TargetOptions O;std::unique_ptr<TargetMachine> TM(T->createTargetMachine("bpf","v4","",O,std::nullopt,std::nullopt,CodeGenOptLevel::Default));auto *LTM=static_cast<LLVMTargetMachine*>(TM.get());M->setTargetTriple("bpf");M->setDataLayout(TM->createDataLayout());legacy::PassManager PM;auto *PC=LTM->createPassConfig(PM);PM.add(PC);PM.add(new MachineModuleInfoWrapperPass(LTM));if(PC->addISelPasses())return 3;PC->addMachinePasses();PC->setInitialized();PM.add(new Groups());PM.run(*M);}
