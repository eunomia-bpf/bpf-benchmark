#include "llvm/MC/TargetRegistry.h"
#include "llvm/MC/MCInstrInfo.h"
#include "llvm/Support/TargetSelect.h"
#include "llvm/Support/raw_ostream.h"
using namespace llvm;
int main(){InitializeAllTargetInfos();InitializeAllTargetMCs();std::string E;auto *T=TargetRegistry::lookupTarget("bpf",E);if(!T)return 1;std::unique_ptr<MCInstrInfo>I(T->createMCInstrInfo());for(unsigned N:{19,358,386})outs()<<N<<" "<<I->getName(N)<<"\n";}
