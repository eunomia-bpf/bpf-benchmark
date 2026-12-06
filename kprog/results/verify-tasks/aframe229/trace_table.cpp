#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Instructions.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/ADT/SmallPtrSet.h"
using namespace llvm;
int main(int n,char**v){LLVMContext C;SMDiagnostic E;auto M=parseIRFile(v[1],E,C);if(!M)return 1;for(auto&F:*M){DenseMap<Instruction*,unsigned>Index;unsigned K=0;for(auto&B:F)for(auto&I:B)Index[&I]=K++;for(auto&B:F)for(auto&I:B)if(auto*A=dyn_cast<AllocaInst>(&I))if(A->getName()=="__a64_tag_cells"){SmallVector<Value*,16>Work{A};SmallPtrSet<Value*,32>Seen;unsigned Printed=0;for(unsigned N=0;N<Work.size();++N){auto*V=Work[N];if(!Seen.insert(V).second)continue;for(auto*U:V->users()){if(isa<PHINode>(U)||isa<SelectInst>(U)||isa<GetElementPtrInst>(U)){Work.push_back(U);continue;}if(isa<LoadInst>(U))continue;if(V!=A && (isa<PHINode>(V)||isa<SelectInst>(V))&&Printed++<8){auto*J=cast<Instruction>(U);outs()<<"function="<<F.getName()<<" instruction="<<Index[J]<<" block="<<J->getParent()->getName()<<" opcode="<<J->getOpcodeName()<<" via=";V->printAsOperand(outs(),false);outs()<<"\n";}}}}}}
