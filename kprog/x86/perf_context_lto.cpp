// Trusted load-time native LTO: current-load functions, data and context ABI.
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/ADT/SmallPtrSet.h"
#include "llvm/BinaryFormat/Magic.h"
#include "llvm/IR/IRBuilder.h"
#include "llvm/IR/InlineAsm.h"
#include "llvm/IR/InstIterator.h"
#include "llvm/IR/Verifier.h"
#include "llvm/IRReader/IRReader.h"
#include "llvm/IR/LegacyPassManager.h"
#include "llvm/MC/TargetRegistry.h"
#include "llvm/Object/ObjectFile.h"
#include "llvm/Passes/PassBuilder.h"
#include "llvm/TargetParser/Host.h"
#include "llvm/Support/CommandLine.h"
#include "llvm/Support/FileSystem.h"
#include "llvm/Support/Program.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/ToolOutputFile.h"
#include "llvm/Support/TargetSelect.h"
#include "llvm/Target/TargetMachine.h"
#include "llvm/Transforms/Utils/GlobalStatus.h"
#include "../libnativeloader/src/native_loader_lto.hpp"
#include "bpf_function_bodies.hpp"
#include "runtime_bpf_callee.hpp"
#include "../../vendor/bpf/native-lpm.h"
#include <memory>
#include <sstream>
#include <functional>
using namespace llvm;

static cl::opt<std::string> Input(cl::Positional, cl::Required);
static cl::opt<std::string> Output("o", cl::Required);
static cl::opt<std::string> Kernel("kernel-btf", cl::Required);
static cl::opt<std::string> Symbol("symbol", cl::Required);
static cl::opt<unsigned> ProgType("prog-type", cl::init(BPF_PROG_TYPE_PERF_EVENT));
static cl::opt<std::string> FunctionBodies("bpf-function-bodies");
static cl::opt<std::string> ImmutableGlobals("immutable-globals");
static cl::opt<std::string> MapTypes("map-types");

// -O3, the level vendor/bpf/Makefile compiles P at, so P and its load-time LTO follow one policy.
static const OptimizationLevel NativeOptLevel = OptimizationLevel::O3;
static const CodeGenOptLevel NativeCodegenLevel = CodeGenOptLevel::Aggressive;

struct NativeMapType {
  int64_t type = 0, inner = 0;
  uint64_t value_size = 0, inner_value_size = 0, key_size = 0;
  bool operator==(const NativeMapType &Other) const {
    return type == Other.type && inner == Other.inner;
  }
};

#define KPROG_STRINGIFY_BODY(...) #__VA_ARGS__
#define KPROG_STRINGIFY(...) KPROG_STRINGIFY_BODY(__VA_ARGS__)
static Error importC(Module &M, Function &Entry, const std::string &Prefix, const std::string &Code);

// Keep the map algorithm in the same C source as native-helpers.h. Only the
// boot layout and actual loaded map shape are supplied by load-time LTO.
static Expected<Function *> importLpmLookup(Module &M, Function &Entry, btf *Types,
                                            uint64_t KeySize, unsigned Index) {
  const auto Prefix = Output + ".lpm." + std::to_string(Index);
  const auto Name = "__native_link_typed_lpm_lookup_" + std::to_string(Index);
  const auto Base = native_lto::offset(Types, "lpm_trie", "map");
  auto Field = [&](const char *Name, bool Word = false) {
    return native_lto::relative(Types, "lpm_trie", Name, Base, Word);
  };
  auto Size = [&](const char *Name) {
    auto Member = native_lto::field(Types, "lpm_trie", Name);
    if (btf__resolve_size(Types, Member.type_id) != 8)
      throw std::runtime_error("LPM metadata requires a native size_t: " + std::string(Name));
    return "*(const unsigned long *)((const char *)map+" + std::to_string(Field(Name)) + ")";
  };
  const auto Bytes = KeySize > 4 ? std::to_string(KeySize - 4) : Size("data_size");
  const auto Maximum = KeySize > 4 ? std::to_string((KeySize - 4) * 8) : Size("max_prefixlen");
  std::ostringstream Code;
  Code << KPROG_STRINGIFY(__KPROG_LPM_CODE) << '\n'
        << "void *" << Name << "(void *map,const void *key) { return __kprog_lpm_lookup(map,key,"
        << Bytes << ',' << Maximum << ',' << Field("root") << ','
        << native_lto::offset(Types, "lpm_trie_node", "child") << ','
        << native_lto::offset(Types, "lpm_trie_node", "prefixlen", true) << ','
        << native_lto::offset(Types, "lpm_trie_node", "flags", true) << ','
        << native_lto::offset(Types, "lpm_trie_node", "data") << "); }\n";
  if (auto E = importC(M, Entry, Prefix, Code.str())) return std::move(E);
  auto *Lookup = M.getFunction(Name);
  if (!Lookup) return native_bpf::failure("LPM helper entry is missing");
  Lookup->setLinkage(GlobalValue::InternalLinkage);
  Lookup->setDSOLocal(true);
  // One search body per key shape; unrolled callers must not each copy it.
  Lookup->removeFnAttr(Attribute::AlwaysInline);
  Lookup->addFnAttr(Attribute::NoInline);
  return Lookup;
}

// Compile helper C with P's flags and link it into M, always inlined.
static Error importC(Module &M, Function &Entry, const std::string &Prefix, const std::string &Code) {
  const auto Source = Prefix + ".c", IR = Prefix + ".ll", Log = Prefix + ".log";
  {
    std::ofstream Out(Source, std::ios::trunc);
    Out << Code;
    Out.close();
    if (!Out) return native_bpf::failure("write helper source: " + Source);
  }
  auto Compiler = sys::findProgramByName("clang-18");
  if (!Compiler) return errorCodeToError(Compiler.getError());
  std::vector<std::string> Args = {*Compiler, "--target=" + M.getTargetTriple(), "-O3",
      "-mgeneral-regs-only", "-fPIC", "-fomit-frame-pointer", "-fno-stack-protector",
      "-fno-asynchronous-unwind-tables", "-fno-unwind-tables", "-S", "-emit-llvm", Source, "-o", IR};
  if (Triple(M.getTargetTriple()).isAArch64())
    Args.insert(Args.end(), {"-mtune=neoverse-n1", "-mno-outline-atomics", "-ffixed-x26"});
  else
    Args.insert(Args.end(), {"-march=native", "-mno-red-zone"});
  const int Status = native_loader_detail::run_subprocess(Args, Log);
  if (Status) {
    const auto Saved = errno;
    auto Diagnostics = MemoryBuffer::getFile(Log);
    return native_bpf::failure("helper C compiler failed (status " + std::to_string(Status) +
        ", errno " + std::to_string(Saved) + "): " +
        (Diagnostics ? (*Diagnostics)->getBuffer().str() : Diagnostics.getError().message()));
  }
  SMDiagnostic Diagnostic;
  auto Imported = parseIRFile(IR, Diagnostic, M.getContext());
  if (!Imported) {
    std::string Message;
    raw_string_ostream Stream(Message);
    Diagnostic.print("helper IR", Stream);
    return native_bpf::failure(Stream.str());
  }
  Imported->setTargetTriple(M.getTargetTriple());
  Imported->setDataLayout(M.getDataLayout());
  for (auto &F : *Imported) if (!F.isDeclaration()) {
    for (const auto *Attribute : {"target-cpu", "target-features", "tune-cpu", "frame-pointer"}) {
      auto Value = Entry.getFnAttribute(Attribute);
      if (Value.isValid()) F.addFnAttr(Value);
    }
    if (Entry.hasFnAttribute(Attribute::NoRedZone)) F.addFnAttr(Attribute::NoRedZone);
    F.addFnAttr(Attribute::AlwaysInline);
  }
  if (Linker::linkModules(M, std::move(Imported)))
    return native_bpf::failure("link helper IR");
  return Error::success();
}

#undef KPROG_STRINGIFY
#undef KPROG_STRINGIFY_BODY

static bool isMapLookup(const CallBase &Call) {
  auto *Callee = Call.getCalledOperand()->stripPointerCasts();
  if (auto *F = dyn_cast<Function>(Callee)) return F->getName() == "bpf_map_lookup_elem";
  auto *Cast = dyn_cast<Operator>(Callee);
  if (!Cast || Cast->getOpcode() != Instruction::IntToPtr) return false;
  Value *Number = Cast->getOperand(0);
  // The compat header keeps helper-ID observations and argument ordering with
  // empty register asm. Its sole output equals the explicitly tied input;
  // retain the side-effecting barrier itself when selecting the callee.
  if (auto *Barrier = dyn_cast<CallBase>(Number)) {
    auto *Asm = dyn_cast<InlineAsm>(Barrier->getCalledOperand());
    if (!Asm || !Asm->getAsmString().empty()) return false;
    auto Constraints = Asm->ParseConstraints();
    int Matching = -1;
    unsigned Outputs = 0;
    for (auto &Constraint : Constraints) if (Constraint.Type == InlineAsm::isOutput) {
      ++Outputs;
      if (!Constraint.isIndirect) Matching = Constraint.MatchingInput;
    }
    if (Outputs != 1 || Matching < 0) return false;
    unsigned Argument = 0;
    for (unsigned I = 0; I < Constraints.size(); ++I) {
      if (int(I) == Matching && Constraints[I].hasArg()) {
        Number = Barrier->getArgOperand(Argument);
        break;
      }
      Argument += Constraints[I].hasArg();
    }
  }
  auto *ID = dyn_cast<ConstantInt>(Number);
  return ID && ID->equalsInt(BPF_FUNC_map_lookup_elem);
}

static Expected<unsigned> lowerMapLookups(Module &M, Function &Entry, StringRef Path,
                                         unsigned &LpmCount) {
  if (Path.empty()) return 0;
  auto File = MemoryBuffer::getFile(Path);
  if (!File) return errorCodeToError(File.getError());
  auto Document = json::parse((*File)->getBuffer());
  if (!Document) return Document.takeError();
  auto *Object = Document->getAsObject();
  if (!Object) return native_bpf::failure("map types require an object");
  DenseMap<const Value *, NativeMapType> Known;
  SmallPtrSet<const Value *, 32> Active;
  for (auto &Item : *Object) {
    auto *Fields = Item.second.getAsObject();
    const StringRef Name = Item.first;
    auto *Global = M.getNamedGlobal(Name);
    // Proof map aliases use the kernel's 15-byte name. Bind an unambiguous
    // original frontend map symbol; an ambiguous alias stays a helper call.
    if (Name.size() == BPF_OBJ_NAME_LEN - 1) {
      Global = nullptr; // An exact 15-byte name can also collide with a longer map.
      for (auto &G : M.globals()) {
        if (G.getSection() != ".maps" ||
            G.getName().take_front(BPF_OBJ_NAME_LEN - 1) != Name) continue;
        if (Global) { Global = nullptr; break; }
        Global = &G;
      }
    }
    if (!Fields || !Global) continue;
    auto Type = Fields->getInteger("type"), Inner = Fields->getInteger("inner_type");
    if (!Type || !Inner) continue;
    Known[Global] = {*Type, *Inner};
    Known[Global].value_size = Fields->getInteger("value_size").value_or(0);
    Known[Global].inner_value_size = Fields->getInteger("inner_value_size").value_or(0);
    Known[Global].key_size = Fields->getInteger("key_size").value_or(0);
    // These are handles rebound to kernel objects, not native map-definition
    // storage. Do not let later optimization read their C initializers.
    Global->setInitializer(nullptr);
    Global->setLinkage(GlobalValue::ExternalLinkage);
    Global->setDSOLocal(false);
  }
  std::function<NativeMapType(Value *)> Infer = [&](Value *V) -> NativeMapType {
    V = V->stripPointerCasts();
    if (auto Found = Known.find(V); Found != Known.end()) return Found->second;
    if (!Active.insert(V).second) return {};
    NativeMapType Type;
    auto Meet = [&](ArrayRef<Value *> Values) {
      NativeMapType Common;
      bool First = true;
      for (auto *Input : Values) {
        auto Current = Infer(Input);
        if (First) { Common = Current; First = false; }
        else {
          if (!(Common == Current)) return NativeMapType{};
          if (Common.value_size != Current.value_size) Common.value_size = 0;
          if (Common.inner_value_size != Current.inner_value_size) Common.inner_value_size = 0;
          if (Common.key_size != Current.key_size) Common.key_size = 0;
        }
      }
      return Common;
    };
    if (auto *Phi = dyn_cast<PHINode>(V)) {
      SmallVector<Value *, 16> Inputs(Phi->incoming_values());
      Type = Meet(Inputs);
    } else if (auto *Select = dyn_cast<SelectInst>(V)) {
      Type = Meet({Select->getTrueValue(), Select->getFalseValue()});
    } else if (auto *Call = dyn_cast<CallBase>(V)) {
      if (Call->arg_size() == 2 && isMapLookup(*Call)) {
        auto Outer = Infer(Call->getArgOperand(0));
        if (Outer.type == BPF_MAP_TYPE_ARRAY_OF_MAPS || Outer.type == BPF_MAP_TYPE_HASH_OF_MAPS) {
          Type.type = Outer.inner;
          Type.value_size = Outer.inner_value_size;
        }
      }
    } else if (auto *Cast = dyn_cast<Operator>(V);
               Cast && (Cast->getOpcode() == Instruction::PtrToInt ||
                        Cast->getOpcode() == Instruction::IntToPtr)) {
      auto *PointerType = Cast->getOpcode() == Instruction::PtrToInt
                            ? Cast->getOperand(0)->getType() : Cast->getType();
      auto *IntegerType = Cast->getOpcode() == Instruction::PtrToInt
                            ? Cast->getType() : Cast->getOperand(0)->getType();
      if (IntegerType->getIntegerBitWidth() == M.getDataLayout().getPointerTypeSizeInBits(PointerType))
        Type = Infer(Cast->getOperand(0));
    } else if (auto *Load = dyn_cast<LoadInst>(V)) {
      auto *GEP = dyn_cast<GEPOperator>(Load->getPointerOperand());
      // An inbounds element load from an immutable pointer table can return
      // only an element of that table. Every alternative must have one type.
      if (!Load->isVolatile() && !Load->isAtomic() && GEP && GEP->isInBounds() &&
          GEP->getNumIndices() == 2 && isa<ConstantInt>(GEP->getOperand(1)) &&
          cast<ConstantInt>(GEP->getOperand(1))->isZero()) {
        auto *Table = dyn_cast<GlobalVariable>(GEP->getPointerOperand());
        auto *Array = Table && Table->isConstant() && Table->hasInitializer()
                        ? dyn_cast<ConstantArray>(Table->getInitializer()) : nullptr;
        if (Array && Array->getType()->getElementType()->isPointerTy()) {
          SmallVector<Value *, 16> Inputs;
          for (auto &Element : Array->operands()) Inputs.push_back(Element.get());
          Type = Meet(Inputs);
        }
      }
    }
    Active.erase(V);
    Known[V] = Type;
    return Type;
  };
  SmallVector<Function *, 16> Functions{&Entry};
  SmallPtrSet<Function *, 16> Seen;
  SmallVector<CallBase *, 64> Calls;
  SmallVector<CallBase *, 64> LpmCalls;
  while (!Functions.empty()) {
    auto *F = Functions.pop_back_val();
    if (!Seen.insert(F).second || F->isDeclaration()) continue;
    for (auto &I : instructions(F)) if (auto *Call = dyn_cast<CallBase>(&I)) {
      if (isMapLookup(*Call) && Call->arg_size() == 2 && Call->getType()->isPointerTy() &&
          Call->getArgOperand(0)->getType()->isPointerTy() &&
          Call->getArgOperand(1)->getType()->isPointerTy()) {
        const auto Type = Infer(Call->getArgOperand(0)).type;
        if (Type == BPF_MAP_TYPE_LPM_TRIE) LpmCalls.push_back(Call);
        if (Type == BPF_MAP_TYPE_ARRAY &&
            !isa<GlobalVariable>(Call->getArgOperand(0)->stripPointerCasts())) Calls.push_back(Call);
      } else if (auto *Callee = Call->getCalledFunction()) Functions.push_back(Callee);
    }
  }
  if (Calls.empty() && LpmCalls.empty()) return 0;
  std::unique_ptr<btf, decltype(&btf__free)> Types(btf__parse(Kernel.c_str(), nullptr), btf__free);
  if (!Types) return native_bpf::failure("cannot read map lookup kernel BTF");
  DenseMap<uint64_t, Function *> LpmLookups;
  for (auto *Call : LpmCalls) {
    const auto KeySize = Infer(Call->getArgOperand(0)).key_size;
    auto *&Lookup = LpmLookups[KeySize];
    if (!Lookup) {
      auto Imported = importLpmLookup(M, Entry, Types.get(), KeySize, LpmLookups.size());
      if (!Imported) return Imported.takeError();
      Lookup = *Imported;
    }
    Call->setCalledFunction(Lookup);
    ++LpmCount;
  }
  if (Calls.empty()) return 0;
  auto ValueSize = Infer(Calls.front()->getArgOperand(0)).value_size;
  for (auto *Call : Calls)
    if (Infer(Call->getArgOperand(0)).value_size != ValueSize) ValueSize = 0;
  auto &C = M.getContext();
  auto *Ptr = PointerType::getUnqual(C);
  auto *Signature = FunctionType::get(Ptr, {Ptr, Ptr}, false);
  auto *Lookup = Function::Create(Signature, GlobalValue::InternalLinkage,
                                 "__native_link_typed_array_lookup", M);
  Lookup->addFnAttr(Attribute::NoInline);
  Lookup->addFnAttr(Attribute::NoUnwind);
  auto *Begin = BasicBlock::Create(C, "entry", Lookup);
  auto *Found = BasicBlock::Create(C, "found", Lookup);
  auto *Missing = BasicBlock::Create(C, "missing", Lookup);
  IRBuilder<> B(Begin);
  auto *Map = Lookup->getArg(0), *Key = Lookup->getArg(1);
  auto Load32 = [&](Value *Base, unsigned Offset) {
    auto *Load = B.CreateLoad(B.getInt32Ty(), B.CreateConstGEP1_64(B.getInt8Ty(), Base, Offset));
    Load->setAlignment(Align(1));
    return Load;
  };
  auto *Index = Load32(Key, 0);
  auto *Limit = Load32(Map, native_lto::offset(Types.get(), "bpf_map", "max_entries", true));
  B.CreateCondBr(B.CreateICmpULT(Index, Limit), Found, Missing);
  B.SetInsertPoint(Missing);
  B.CreateRet(ConstantPointerNull::get(Ptr));
  B.SetInsertPoint(Found);
  auto Base = native_lto::offset(Types.get(), "bpf_array", "map");
  auto *Mask = Load32(Map, native_lto::relative(Types.get(), "bpf_array", "index_mask", Base, true));
  Value *Stride = ValueSize ? B.getInt64((ValueSize + 7) & ~uint64_t(7)) :
      B.CreateZExt(Load32(Map, native_lto::relative(Types.get(), "bpf_array", "elem_size", Base, true)), B.getInt64Ty());
  auto *Offset = B.CreateMul(B.CreateZExt(B.CreateAnd(Index, Mask), B.getInt64Ty()),
                             Stride);
  auto *Values = B.CreateConstGEP1_64(B.getInt8Ty(), Map,
                 native_lto::relative(Types.get(), "bpf_array", "value", Base));
  B.CreateRet(B.CreateGEP(B.getInt8Ty(), Values, Offset));
  for (auto *Call : Calls) Call->setCalledFunction(Signature, Lookup);
  return Calls.size();
}

static Expected<unsigned> foldImmutableGlobals(Module &M, StringRef Path) {
  if (Path.empty()) return 0;
  auto Facts = MemoryBuffer::getFile(Path);
  if (!Facts) return errorCodeToError(Facts.getError());
  auto Document = json::parse((*Facts)->getBuffer());
  if (!Document) return Document.takeError();
  auto *Values = Document->getAsObject();
  if (!Values) return native_bpf::failure("immutable globals require an object");
  const auto &DL = M.getDataLayout();
  SmallVector<LoadInst *, 32> Loads;
  for (auto &F : M) for (auto &I : instructions(F))
    if (auto *L = dyn_cast<LoadInst>(&I)) Loads.push_back(L);
  unsigned Folded = 0;
  for (auto *L : Loads) {
    int64_t Offset = 0;
    auto *G = dyn_cast<GlobalVariable>(GetPointerBaseWithConstantOffset(
        L->getPointerOperand(), Offset, DL));
    // Aggregate layouts can differ between BPF and native. Only consume a
    // complete scalar whose native storage matches its bound DATASEC bytes.
    if (!G || Offset || L->isAtomic() || !G->getValueType()->isIntegerTy() ||
        G->getValueType() != L->getType() || L->getType()->getIntegerBitWidth() > 64) continue;
    auto Text = Values->getString(G->getName());
    const auto Width = DL.getTypeStoreSize(L->getType()).getFixedValue();
    if (!Text || Text->size() != Width * 2) continue;
    uint64_t Bits = 0;
    for (size_t I = 0; I < Width; ++I) {
      unsigned Byte;
      if (Text->substr(I * 2, 2).getAsInteger(16, Byte))
        return native_bpf::failure("malformed immutable scalar bytes");
      Bits |= uint64_t(Byte) << (8 * (DL.isLittleEndian() ? I : Width - I - 1));
    }
    L->replaceAllUsesWith(ConstantInt::get(L->getType(), Bits));
    L->eraseFromParent(); ++Folded;
  }
  return Folded;
}

int main(int argc, char **argv) {
  cl::ParseCommandLineOptions(argc, argv);
  LLVMContext C;
  SMDiagnostic Error;
  auto File = MemoryBuffer::getFile(Input);
  if (!File) { errs() << File.getError().message() << '\n'; return 1; }
  auto Buffer = (*File)->getMemBufferRef();
  if (identify_magic(Buffer.getBuffer()) == file_magic::elf_relocatable) {
    auto Object = object::ObjectFile::createObjectFile(Buffer);
    if (!Object) { errs() << toString(Object.takeError()) << '\n'; return 1; }
    bool Found = false;
    for (auto Section : (*Object)->sections()) {
      auto Name = Section.getName();
      if (!Name) { errs() << toString(Name.takeError()) << '\n'; return 1; }
      if (*Name != ".llvmbc") continue;
      auto Bytes = Section.getContents();
      if (!Bytes) { errs() << toString(Bytes.takeError()) << '\n'; return 1; }
      Buffer = MemoryBufferRef(*Bytes, Input); Found = true; break;
    }
    if (!Found) { errs() << "native LTO needs embedded LLVM IR in P\n"; return 1; }
  }
  auto M = parseIR(Buffer, Error, C);
  if (!M) { Error.print(argv[0], errs()); return 1; }
  if (!FunctionBodies.empty()) {
    auto Facts = MemoryBuffer::getFile(FunctionBodies);
    if (!Facts) { errs() << Facts.getError().message() << '\n'; return 1; }
    auto Document = json::parse((*Facts)->getBuffer());
    if (!Document) { errs() << toString(Document.takeError()) << '\n'; return 1; }
    unsigned index = 0;
    const auto callee_compiler = std::filesystem::path(argv[0]).parent_path() / "kprog-bpf-callee-ir";
    auto lower = [&](Function &function, ArrayRef<bpf_insn> code) -> llvm::Error {
      auto *entry = M->getFunction(Symbol);
      if (!entry) return native_bpf::failure("native LTO entry is missing: " + Symbol);
      return lowerRuntimeBpfCallee(function, code, *entry, callee_compiler,
                                   Output + ".callee." + std::to_string(index++));
    };
    if (auto E = native_bpf::materializeFunctions(*M, *Document, lower)) {
      errs() << toString(std::move(E)) << '\n'; return 1;
    }
  }
  auto *F = M->getFunction(Symbol);
  if (!F || F->isDeclaration() || F->arg_empty()) {
    errs() << "native LTO entry is missing: " << Symbol << '\n'; return 1;
  }
  // A static ELF entry is still the selected public program boundary. Keep
  // its ABI and body alive through both module optimization pipelines.
  F->setLinkage(GlobalValue::ExternalLinkage);
  F->setDSOLocal(true);
  // The object carries every program of P; only the selected entry's closure belongs to this output.
  for (auto &Other : *M)
    if (&Other != F && !Other.isDeclaration()) Other.setLinkage(GlobalValue::InternalLinkage);
  // A .maps definition is the descriptor the user loader reads from the BPF object; native-link binds the
  // symbol to the live map. Its initializer (a program array's function pointers) only keeps every
  // program of P alive.
  for (auto &G : M->globals()) {
    if (G.hasSection() && G.getSection() == ".maps" && G.hasInitializer())
      G.setInitializer(Constant::getNullValue(G.getValueType()));
    // Mutable source globals share the application's BPF data map across
    // entries through their original names and interposable map binding.
    else if (G.hasLocalLinkage() && !G.isConstant()) {
      // Initializer-only private storage follows normal constant folding.
      GlobalStatus Status;
      if (!GlobalStatus::analyzeGlobal(&G, Status) &&
          Status.StoredType == GlobalStatus::NotStored) continue;
      G.setLinkage(GlobalValue::ExternalLinkage);
      G.setDSOLocal(false);
    }
  }
  InitializeNativeTarget(); InitializeNativeTargetAsmPrinter(); InitializeNativeTargetAsmParser();
  LLVMInitializeAArch64TargetInfo(); LLVMInitializeAArch64Target();
  LLVMInitializeAArch64TargetMC(); LLVMInitializeAArch64AsmPrinter(); LLVMInitializeAArch64AsmParser();
  std::string TargetError;
  auto *Target = TargetRegistry::lookupTarget(M->getTargetTriple(), TargetError);
  if (!Target) { errs() << TargetError << '\n'; return 1; }
  TargetOptions Options;
  std::unique_ptr<TargetMachine> Machine(Target->createTargetMachine(
      M->getTargetTriple(), F->getFnAttribute("target-cpu").isValid()
          ? F->getFnAttribute("target-cpu").getValueAsString() : sys::getHostCPUName(), "", Options,
      Reloc::PIC_, std::nullopt, NativeCodegenLevel));
  M->setDataLayout(Machine->createDataLayout());
  auto Folded = foldImmutableGlobals(*M, ImmutableGlobals);
  if (!Folded) { errs() << toString(Folded.takeError()) << '\n'; return 1; }
  if (!ImmutableGlobals.empty()) errs() << "immutable scalar loads folded: " << *Folded << '\n';
  LoopAnalysisManager LAM; FunctionAnalysisManager FAM;
  CGSCCAnalysisManager CGAM; ModuleAnalysisManager MAM;
  PassBuilder PB(Machine.get());
  PB.registerModuleAnalyses(MAM); PB.registerCGSCCAnalyses(CGAM);
  PB.registerFunctionAnalyses(FAM); PB.registerLoopAnalyses(LAM);
  PB.crossRegisterProxies(LAM, FAM, CGAM, MAM);
  // Embedded cc1 IR precedes promotion/inlining; expose its context uses first.
  PB.buildPerModuleDefaultPipeline(NativeOptLevel).run(*M, MAM);
  try {
    unsigned Converted = 0;
    if (ProgType == BPF_PROG_TYPE_PERF_EVENT) {
      std::unique_ptr<btf, decltype(&btf__free)> Types(
        btf__parse(Kernel.c_str(), nullptr), btf__free);
      if (!Types) { errs() << "cannot read boot kernel BTF\n"; return 1; }
      auto Regs = native_lto::field(Types.get(), "bpf_perf_event_data", "regs");
      auto Period = native_lto::field(Types.get(), "bpf_perf_event_data", "sample_period");
      auto Addr = native_lto::field(Types.get(), "bpf_perf_event_data", "addr");
      int64_t RegSize = btf__resolve_size(Types.get(), Regs.type_id);
      if (RegSize < 0) throw std::runtime_error("cannot resolve PERF_EVENT registers size");
      auto RegPointer = native_lto::offset(Types.get(), "bpf_perf_event_data_kern", "regs");
      auto DataPointer = native_lto::offset(Types.get(), "bpf_perf_event_data_kern", "data");
      auto DataPeriod = native_lto::offset(Types.get(), "perf_sample_data", "period");
      auto DataAddr = native_lto::offset(Types.get(), "perf_sample_data", "addr");
      const auto &DL = M->getDataLayout();
      auto *Ctx = F->getArg(0);
      // The manifest native object is partly in physical form already: a
      // pointer-typed load of the physical pointer slot IS the view. Re-wrapping
      // it adds a second dereference (regs.r15, whose public offset is 0, read
      // as the regs pointer), which faults at the first field access.
      SmallVector<LoadInst *, 32> Loads;
      for (auto &I : instructions(F)) {
        auto *L = dyn_cast<LoadInst>(&I);
        if (!L || getUnderlyingObject(L->getPointerOperand()) != Ctx) continue;
        int64_t Offset = 0;
        GetPointerBaseWithConstantOffset(L->getPointerOperand(), Offset, DL);
        if (L->getType()->isPointerTy() &&
            (Offset == RegPointer || Offset == DataPointer)) continue;
        Loads.push_back(L);
      }
      for (auto *L : Loads) {
        int64_t Offset = 0;
        auto *Base = GetPointerBaseWithConstantOffset(L->getPointerOperand(), Offset, DL);
        int64_t Width = DL.getTypeStoreSize(L->getType()).getFixedValue();
        int64_t PointerOffset, FieldOffset;
        if (Base != Ctx) throw std::runtime_error("dynamic PERF_EVENT public offset");
        if (Offset >= Regs.offset && Offset + Width <= Regs.offset + RegSize) {
          PointerOffset = RegPointer; FieldOffset = Offset - Regs.offset;
        } else if (Offset >= Period.offset && Offset + Width <= Period.offset + 8) {
          PointerOffset = DataPointer; FieldOffset = DataPeriod + Offset - Period.offset;
        } else if (Offset >= Addr.offset && Offset + Width <= Addr.offset + 8) {
          PointerOffset = DataPointer; FieldOffset = DataAddr + Offset - Addr.offset;
        } else throw std::runtime_error("unmapped PERF_EVENT public offset " + std::to_string(Offset));
        IRBuilder<> B(L);
        auto *Slot = B.CreateConstGEP1_64(B.getInt8Ty(), Ctx, PointerOffset);
        auto *View = B.CreateLoad(PointerType::getUnqual(C), Slot, "physical_perf_context");
        L->setOperand(0, B.CreateConstGEP1_64(B.getInt8Ty(), View, FieldOffset));
        L->setMetadata(LLVMContext::MD_tbaa, nullptr);
      }
      // Helper and tail-call operands still name the original physical context.
      F->setMemoryEffects(MemoryEffects::unknown());
      F->removeParamAttr(0, Attribute::Dereferenceable);
      F->removeParamAttr(0, Attribute::DereferenceableOrNull);
      Converted = Loads.size();
    }
    if (ProgType == BPF_PROG_TYPE_XDP) {
      std::unique_ptr<btf, decltype(&btf__free)> Types(
        btf__parse(Kernel.c_str(), nullptr), btf__free);
      if (!Types) { errs() << "cannot read boot kernel BTF\n"; return 1; }
      const auto Public = native_lto::field(Types.get(), "xdp_md", "ingress_ifindex");
      const auto Rxq = native_lto::offset(Types.get(), "xdp_buff", "rxq");
      const auto Dev = native_lto::offset(Types.get(), "xdp_rxq_info", "dev");
      const auto Index = native_lto::offset(Types.get(), "net_device", "ifindex");
      const auto &DL = M->getDataLayout();
      auto *Ctx = F->getArg(0);
      for (auto &I : instructions(F)) {
        auto *L = dyn_cast<LoadInst>(&I);
        if (!L || !L->getType()->isIntegerTy(32)) continue;
        auto *G = dyn_cast<GetElementPtrInst>(L->getPointerOperand()->stripPointerCasts());
        auto *T = G ? dyn_cast<StructType>(G->getSourceElementType()) : nullptr;
        // Public field identity matters: physical pointer bits and stack copies
        // may use the same byte offset without naming this context field.
        if (!T || !T->hasName() || T->getName() != "struct.xdp_md") continue;
        int64_t Offset = 0;
        if (GetPointerBaseWithConstantOffset(L->getPointerOperand(), Offset, DL) != Ctx ||
            Offset != Public.offset) continue;
        IRBuilder<> B(L);
        auto *Queue = B.CreateLoad(PointerType::getUnqual(C),
          B.CreateConstGEP1_64(B.getInt8Ty(), Ctx, Rxq));
        auto *Device = B.CreateLoad(PointerType::getUnqual(C),
          B.CreateConstGEP1_64(B.getInt8Ty(), Queue, Dev));
        L->setOperand(0, B.CreateConstGEP1_64(B.getInt8Ty(), Device, Index));
        L->setMetadata(LLVMContext::MD_tbaa, nullptr);
        ++Converted;
      }
      if (Converted) {
        F->setMemoryEffects(MemoryEffects::unknown());
        F->removeParamAttr(0, Attribute::Dereferenceable);
        F->removeParamAttr(0, Attribute::DereferenceableOrNull);
      }
      errs() << "XDP ifindex LTO converted loads: " << Converted << '\n';
    }
    unsigned LpmCount = 0;
    auto Arrays = lowerMapLookups(*M, *F, MapTypes, LpmCount);
    if (!Arrays) { errs() << toString(Arrays.takeError()) << '\n'; return 1; }
    if (!MapTypes.empty()) errs() << "typed ARRAY lookups lowered: " << *Arrays << '\n';
    if (!MapTypes.empty()) errs() << "typed LPM lookups lowered: " << LpmCount << '\n';
    if (verifyModule(*M, &errs())) return 1;
    std::error_code EC;
    ToolOutputFile Out(Output, EC, sys::fs::OF_None);
    if (EC) { errs() << EC.message() << '\n'; return 1; }
    // Map lowering imports functions and changes calls after the first O3.
    MAM.invalidate(*M, PreservedAnalyses::none());
    PB.buildPerModuleDefaultPipeline(NativeOptLevel).run(*M, MAM);
    legacy::PassManager Codegen;
    if (Machine->addPassesToEmitFile(Codegen, Out.os(), nullptr, CodeGenFileType::ObjectFile)) {
      errs() << "target cannot emit a native object\n"; return 1;
    }
    Codegen.run(*M); Out.keep();
    if (ProgType == BPF_PROG_TYPE_PERF_EVENT)
      errs() << "PERF_EVENT LTO converted loads: " << Converted << '\n';
  } catch (const std::exception &E) { errs() << E.what() << '\n'; return 1; }
}
