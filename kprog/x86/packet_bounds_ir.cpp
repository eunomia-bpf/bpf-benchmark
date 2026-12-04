#include "llvm/Transforms/Utils/BasicBlockUtils.h"
// Shared verifier-shaping IR stage for the x86 and arm64 specializations.
// Memory typing and range operations preserve the existing native predicates.
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/Analysis/InstructionSimplify.h"
#include "llvm/Analysis/ConstantFolding.h"
#include "llvm/ADT/SetVector.h"
#include "llvm/ADT/SmallPtrSet.h"
#include "llvm/IR/CFG.h"
#include "llvm/IR/ConstantRange.h"
#include "llvm/IR/Dominators.h"
#include "llvm/IR/IRBuilder.h"
#include "llvm/IR/DIBuilder.h"
#include "llvm/IR/InstIterator.h"
#include "llvm/IR/InlineAsm.h"
#include "llvm/IR/IntrinsicInst.h"
#include "llvm/IR/Module.h"
#include "llvm/IR/Verifier.h"
#include "llvm/IRReader/IRReader.h"
#include "llvm/Bitcode/BitcodeWriter.h"
#include "llvm/Support/CommandLine.h"
#include "llvm/Support/FileSystem.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/ModRef.h"
#include "llvm/Support/KnownBits.h"
#include "llvm/Support/ToolOutputFile.h"
#include <linux/bpf.h>
#include "../../kinsn/module/include/native_lab_input.h"
#include <algorithm>
#include <cstddef>
using namespace llvm;
static cl::opt<std::string> Input(cl::Positional,cl::Required);
static cl::opt<std::string> Output("o",cl::Required);
// The private arena's IR type name is ISA-specific: x86's body names a
// union, arm64's volatile arena is anonymous (%union.anon). Accepted names
// come from -stack-arena and default to the x86 spelling.
static cl::list<std::string> StackArena("stack-arena",cl::CommaSeparated);
static const std::set<std::string> &arenaNames() {
  static const std::set<std::string> names=[] {
    std::set<std::string> result;
    for (const auto &name:StackArena) result.insert(name);
    if (result.empty()) result.insert("union.x86_sim_stack_mem");
    return result;
  }();
  return names;
}
namespace verifier_shaping {
static bool tied_identity(CallBase *call,InlineAsm *assembly) {
  return assembly->getAsmString().empty() && assembly->getConstraintString()=="=r,0" &&
      call->arg_size()==1 && call->getType()==call->getArgOperand(0)->getType();
}
// The interpreter's private arena is a local memory block. Clight volatile
// accesses to this block have ordinary Mem load/store semantics and trace E0;
// volatile global/context accesses remain externally observable. Expose only
// the private arena to LLVM's normal scalar replacement and dead-store passes.
static unsigned normalize_private_stack_accesses(Module &module) {
  unsigned count=0;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    Value *pointer=nullptr;
    auto *load=dyn_cast<LoadInst>(&instruction);
    auto *store=dyn_cast<StoreInst>(&instruction);
    if (load && load->isVolatile() && !load->isAtomic()) pointer=load->getPointerOperand();
    if (store && store->isVolatile() && !store->isAtomic()) pointer=store->getPointerOperand();
    if (!pointer) continue;
    SmallVector<const Value *,4> objects;
    getUnderlyingObjects(pointer,objects);
    if (objects.empty()) continue;
    bool private_stack=true;
    for (auto *object:objects) {
      auto *local=dyn_cast<AllocaInst>(object);
      auto *type=local?dyn_cast<StructType>(local->getAllocatedType()):nullptr;
      if (!type || !arenaNames().count(type->getName().str())) {
        private_stack=false;break;
      }
    }
    if (!private_stack) continue;
    if (load) load->setVolatile(false);else store->setVolatile(false);
    ++count;
  }
  return count;
}
// A tied empty asm with an integer constant emits no operation and returns
// exactly those bits. Propagate newly exposed integer constants through pure
// constant expressions to their next identity, so chains reach a fixed point.
// Live operands, pointer identities, clobbers and real assembly stay opaque.
static unsigned fold_constant_identities(Module &module) {
  SmallSetVector<Instruction *,32> pending;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    if (instruction.getType()->isIntegerTy()) pending.insert(&instruction);
  }
  unsigned identities=0;
  while (!pending.empty()) {
    auto *instruction=pending.pop_back_val();
    ConstantInt *constant=nullptr;
    if (auto *call=dyn_cast<CallInst>(instruction)) {
      auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
      // A constant ALU32 self move has the same i32 bits. Keep live-input
      // moves: their physical zero extension preserves verifier bounds.
      if (assembly && !assembly->isAlignStack() && !assembly->canThrow() &&
          (tied_identity(call,assembly) ||
           (assembly->getAsmString()=="$0 = $0" &&
            assembly->getConstraintString()=="=w,0" && call->arg_size()==1 &&
            call->getType()->isIntegerTy(32) &&
            call->getArgOperand(0)->getType()==call->getType())))
        constant=dyn_cast<ConstantInt>(call->getArgOperand(0));
      if (constant) ++identities;
    } else if (isa<BinaryOperator,CastInst,CmpInst,SelectInst,PHINode>(instruction)) {
      constant=dyn_cast_or_null<ConstantInt>(
          ConstantFoldInstruction(instruction,module.getDataLayout()));
    }
    if (!constant) continue;
    for (auto *user:instruction->users())
      if (auto *next=dyn_cast<Instruction>(user))
        if (next!=instruction && next->getType()->isIntegerTy()) pending.insert(next);
    instruction->replaceAllUsesWith(constant);instruction->eraseFromParent();
  }
  return identities;
}
// A tied empty register template returns its input bits. Freeze also models
// a concrete register value when LLVM represents the incoming value as undef
// or poison, while retaining defined input bits. Pointer and memory-clobber
// templates retain their existing treatment.
static unsigned normalize_live_integer_identities(Module &module) {
  SmallVector<CallInst *,16> calls;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *call=dyn_cast<CallInst>(&instruction);
    if (!call || !call->getType()->isIntegerTy()) continue;
    auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
    if (assembly && tied_identity(call,assembly) && !assembly->isAlignStack() &&
        !assembly->canThrow()) calls.push_back(call);
  }
  for (auto *call:calls) {
    IRBuilder<> builder(call);builder.SetCurrentDebugLocation(call->getDebugLoc());
    auto *value=builder.CreateFreeze(call->getArgOperand(0),"register_bits");
    call->replaceAllUsesWith(value);call->eraseFromParent();
  }
  return calls.size();
}
// Whether a value's bits originate in a pointer: a ptrtoint, a register's
// frozen concrete bits, or any constant add/sub on top of one. The simulator
// keeps a lane as "ptrtoint + scaled register bits" (%2795 = add i64
// %register_bits, %ptrtoint in OTel request 10's retained IR), so adding a
// scalar to a pointer still yields pointer-derived bits; ending the walk at
// that add is what left the stack-pointer subtraction at B PC1583 in place.
static bool pointer_bits(Value *value) {
  while (true) {
    if (auto *freeze=dyn_cast<FreezeInst>(value)) { value=freeze->getOperand(0); continue; }
    if (isa<PtrToIntOperator>(value)) return true;
    auto *operation=dyn_cast<Operator>(value);
    if (!operation) return false;
    auto opcode=operation->getOpcode();
    if ((opcode==Instruction::Add || opcode==Instruction::Sub) &&
        isa<ConstantInt>(operation->getOperand(1))) { value=operation->getOperand(0); continue; }
    if (opcode==Instruction::Add && isa<ConstantInt>(operation->getOperand(0))) {
      value=operation->getOperand(1);continue;
    }
    if (opcode==Instruction::Add) {
      if (pointer_bits(operation->getOperand(0))) { value=operation->getOperand(0); continue; }
      if (pointer_bits(operation->getOperand(1))) { value=operation->getOperand(1); continue; }
    }
    return false;
  }
}
// A pointer difference may only be verifier-legal on its original CFG path.
// Keep the arithmetic there: pure SUB can otherwise be speculated before a
// tag test, exposing scalar-minus-pointer on an infeasible stack-pointer path.
// A scalar minuend with a pointer subtrahend is the same speculation hazard:
// hoisted above the tag test it reaches the verifier as "scalar - arena".
static unsigned anchor_pointer_differences(Module &module) {
  SmallVector<BinaryOperator *,16> differences;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *difference=dyn_cast<BinaryOperator>(&instruction);
    if (difference && difference->getOpcode()==Instruction::Sub &&
        difference->getType()->isIntegerTy(64) &&
        pointer_bits(difference->getOperand(1)))
      differences.push_back(difference);
  }
  for (auto *difference:differences) {
    auto *type=difference->getType();
    IRBuilder<> relative(difference);
    relative.SetCurrentDebugLocation(difference->getDebugLoc());
    // Recover the exact scalar offset in (arena + offset + induction) - arena.
    // The pointer-add template preserves all 64 bits. Cancelling its identical
    // base keeps the loop bounds on the scalar instead of a pointer difference.
    Value *base=difference->getOperand(1);
    std::function<Value *(Value *)> offset=[&](Value *value) -> Value * {
      if (value==base) return ConstantInt::get(type,0);
      if (auto *add=dyn_cast<BinaryOperator>(value)) {
        if (add->getOpcode()!=Instruction::Add) return nullptr;
        for (unsigned side=0;side<2;++side)
          if (auto *part=offset(add->getOperand(side)))
            return relative.CreateAdd(part,add->getOperand(1-side));
      }
      auto *cast=dyn_cast<PtrToIntOperator>(value);
      auto *call=cast?dyn_cast<CallInst>(cast->getPointerOperand()):nullptr;
      auto *assembly=call?dyn_cast<InlineAsm>(call->getCalledOperand()):nullptr;
      if (assembly && assembly->getAsmString()=="$0 += $1" &&
          assembly->getConstraintString()=="=r,r,0" && call->arg_size()==2 &&
          call->getArgOperand(0)->getType()==type &&
          call->getArgOperand(1)->getType()->isPointerTy() &&
          isa<Constant>(call->getArgOperand(1)) &&
          ConstantFoldCastOperand(Instruction::PtrToInt,
              dyn_cast<Constant>(call->getArgOperand(1)),type,module.getDataLayout())==base)
        return call->getArgOperand(0);
      return nullptr;
    };
    if (auto *scalar=offset(difference->getOperand(0))) {
      difference->replaceAllUsesWith(scalar);difference->eraseFromParent();
      continue;
    }
    auto *signature=FunctionType::get(type,{type,type},false);
    auto *operation=InlineAsm::get(signature,"$0 -= $2","=r,0,r",true);
    IRBuilder<> builder(difference);builder.SetCurrentDebugLocation(difference->getDebugLoc());
    auto *result=builder.CreateCall(operation,
        {difference->getOperand(0),difference->getOperand(1)},"pointer_difference");
    difference->replaceAllUsesWith(result);difference->eraseFromParent();
  }
  return differences.size();
}
// P tests a 16-bit field by its high bits, "(x & 0xff00) <= 0x7c00", and then
// uses x itself as a map index. The verifier bounds the masked copy only, so
// the later x + base is an unbounded map-value offset. For a contiguous mask
// M = 2^n - 2^k and a constant K that is a multiple of 2^k, (x & M) cmp K is
// the same predicate as (x & (2^n - 1)) cmp (K | (2^k - 1)) for ule/ugt, and
// as (x & (2^n - 1)) cmp K for ult/uge. The rewritten test is on the low-bit
// window, the value the field uses, so the verifier bounds that register.
static unsigned widen_high_mask_compares(Module &module) {
  SmallVector<ICmpInst *,16> compares;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *compare=dyn_cast<ICmpInst>(&instruction);
    if (!compare || !compare->getOperand(0)->getType()->isIntegerTy()) continue;
    auto predicate=compare->getPredicate();
    if (predicate!=ICmpInst::ICMP_ULT && predicate!=ICmpInst::ICMP_ULE &&
        predicate!=ICmpInst::ICMP_UGT && predicate!=ICmpInst::ICMP_UGE) continue;
    auto *constant=dyn_cast<ConstantInt>(compare->getOperand(1));
    auto *mask=dyn_cast<BinaryOperator>(compare->getOperand(0));
    if (!constant || !mask || mask->getOpcode()!=Instruction::And) continue;
    auto *bits=dyn_cast<ConstantInt>(mask->getOperand(1));
    if (!bits || bits->getBitWidth()>64) continue;
    uint64_t m=bits->getZExtValue(),k=constant->getZExtValue();
    if (!m) continue;
    unsigned low=__builtin_ctzll(m);
    if (!low) continue;
    uint64_t span=m>>low;
    if (span&(span+1)) continue;      // not one contiguous run of ones
    if (k&((1ULL<<low)-1)) continue;  // K is not a multiple of 2^k
    compares.push_back(compare);
  }
  for (auto *compare:compares) {
    auto *mask=cast<BinaryOperator>(compare->getOperand(0));
    auto *bits=cast<ConstantInt>(mask->getOperand(1));
    auto *constant=cast<ConstantInt>(compare->getOperand(1));
    uint64_t m=bits->getZExtValue(),k=constant->getZExtValue();
    unsigned low=__builtin_ctzll(m);
    uint64_t window=m|((1ULL<<low)-1);
    auto predicate=compare->getPredicate();
    uint64_t bound=(predicate==ICmpInst::ICMP_ULE || predicate==ICmpInst::ICMP_UGT)?
        (k|((1ULL<<low)-1)):k;
    IRBuilder<> builder(compare);builder.SetCurrentDebugLocation(compare->getDebugLoc());
    auto *type=bits->getType();
    auto *field=builder.CreateAnd(mask->getOperand(0),ConstantInt::get(type,window),"field_bits");
    compare->replaceAllUsesWith(builder.CreateICmp(predicate,field,ConstantInt::get(type,bound)));
    compare->eraseFromParent();
  }
  return compares.size();
}
// The high-word test (a | b) < 2^32 bounds each operand separately.
// Keep that exact predicate as two scalar comparisons: the stock verifier
// propagates each comparison to its operand, whereas a comparison on the OR
// result only narrows the result. The empty high-word arm then retains the
// native nonzero divisor's range when its low word is used by a DIV32.
static unsigned split_or_high_word_predicates(Module &module) {
  SmallVector<ICmpInst *,16> compares;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *compare=dyn_cast<ICmpInst>(&instruction);
    if (!compare || !compare->getOperand(0)->getType()->isIntegerTy(64)) continue;
    auto predicate=compare->getPredicate();
    if (predicate!=ICmpInst::ICMP_ULT && predicate!=ICmpInst::ICMP_UGE &&
        predicate!=ICmpInst::ICMP_ULE && predicate!=ICmpInst::ICMP_UGT) continue;
    auto *limit=dyn_cast<ConstantInt>(compare->getOperand(1));
    auto *joined=dyn_cast<BinaryOperator>(compare->getOperand(0));
    bool inclusive=predicate==ICmpInst::ICMP_ULE || predicate==ICmpInst::ICMP_UGT;
    if (!limit || limit->getZExtValue() != ((1ULL << 32) - inclusive) ||
        !joined || joined->getOpcode()!=Instruction::Or) continue;
    compares.push_back(compare);
  }
  for (auto *compare:compares) {
    auto *joined=cast<BinaryOperator>(compare->getOperand(0));
    auto *type=compare->getOperand(0)->getType();
    auto *signature=FunctionType::get(type,{type,type,type},false);
    // This scalar expression has the same value for every pair of input
    // words. Keeping the comparisons in one template prevents LLVM from
    // combining their equivalent conditions back into the OR comparison.
    auto *operation=InlineAsm::get(signature,
        "$0 = 0\nif $1 >= $3 goto +2\nif $2 >= $3 goto +1\n$0 = 1",
        "=&r,r,r,r",false);
    IRBuilder<> builder(compare);builder.SetCurrentDebugLocation(compare->getDebugLoc());
    auto *result=builder.CreateCall(operation,{joined->getOperand(0),
        joined->getOperand(1),ConstantInt::get(type,1ULL << 32)},"or_high_word_test");
    bool inverted=compare->getPredicate()==ICmpInst::ICMP_UGE ||
        compare->getPredicate()==ICmpInst::ICMP_UGT;
    compare->replaceAllUsesWith(builder.CreateICmp(inverted?ICmpInst::ICMP_EQ:ICmpInst::ICMP_NE,
        result,ConstantInt::get(type,0)));
    compare->eraseFromParent();
  }
  return compares.size();
}
// A PTR_TO_STACK operand cannot take part in any subtraction, in either
// position, and bounding the partner scalar does not help: the stock verifier
// refuses "scalar - stack_ptr", "stack_ptr - scalar" and "0 - stack_ptr"
// alike (adjust_ptr_min_max_vals and check_reg_sane_offset, verifier.c; every
// row loaded through the real kernel in
// kprog/results/otel-ptr-scalar-20261120). Two shapes carry such a
// subtraction into B.
//
// 1. Nested. OTel's is
//      %inner = sub i64 %s, %p        ; %p = ptrtoint (the simulator's frame)
//      %outer = sub i64 32, %inner    ; 32 - (s - p)
//      icmp ult %outer, 8
//    which is integer-identical to
//      %outer = add i64 (sub i64 32, %s), %p
//    - one subtraction of two scalars plus a pointer add, both legal.
// 2. Direct, %outer = sub i64 A, frame, with the frame as the subtrahend
//    (%1977 - %1976, OTel request 10 insn 1583). anchor_pointer_differences
//    keeps these on their own path, so the frame is still the operand there.
//
// The direct form leaves the subtraction in place and launders the frame
// instead, through a stack slot that ends up holding a scalar with the
// frame's exact bits. Nothing simpler works: a 32-bit store straight from
// the live stack-pointer register is refused ("invalid size of register
// spill"), any 32-bit ALU operation on the pointer is refused ("32-bit
// pointer arithmetic prohibited"), a 64-bit self-move keeps the pointer
// ("r1 = r1"), and "pointer -= pointer" is not expressible in IR. The one
// encoding the verifier takes is a 32-bit self-move of a 32-bit register,
// "w1 = w1" (bc), and that is what frame_scalar emits. Every step is exact
// in the 64-bit domain.
static unsigned eliminate_stack_pointer_subtractions(Module &module) {
  /* Decompose a value into the simulator's own frame plus a constant
   * offset: ptrtoint of an alloca, through constant adds and subtracts. */
  auto frame_offset=[](Value *value,int64_t &offset,AllocaInst **alloca) {
    offset=0;
    while (auto *operation=dyn_cast<Operator>(value)) {
      auto opcode=operation->getOpcode();
      if (opcode!=Instruction::Add && opcode!=Instruction::Sub) break;
      if (auto *constant=dyn_cast<ConstantInt>(operation->getOperand(1))) {
        offset+=(opcode==Instruction::Add?1:-1)*constant->getSExtValue();
        value=operation->getOperand(0);continue;
      }
      if (opcode!=Instruction::Add) break;
      if (auto *constant=dyn_cast<ConstantInt>(operation->getOperand(0))) {
        offset+=constant->getSExtValue();value=operation->getOperand(1);continue;
      }
      break;
    }
    auto *cast=dyn_cast<PtrToIntOperator>(value);
    if (alloca) *alloca=cast?dyn_cast<AllocaInst>(cast->getOperand(0)):nullptr;
    return cast && isa<AllocaInst>(cast->getOperand(0));
  };
  auto stack_pointer=[&](Value *value) { int64_t offset; return frame_offset(value,offset,nullptr); };
  /* The frame as a scalar, once per frame alloca, materialised in the entry
   * block so it dominates every use; the frame's own ptrtoint may sit in a
   * later block.
   *
   * The 64-bit store alone leaves the slot a stack-pointer slot, and a
   * 32-bit store straight from that register is refused ("invalid size of
   * register spill"), so the register has to stop being a pointer first. A
   * 32-bit ALU operation is refused on a pointer ("32-bit pointer arithmetic
   * prohibited"), a 64-bit self-move keeps the pointer, and every 32-bit
   * reload variant is refused, so the only encoding that drops it is the
   * 32-bit self-move "w1 = w1" (bc). clang does not emit it for a bare
   * trunc - it coalesces the value straight into the 32-bit store - and a
   * one-line form lets the backend pick a different register for the store,
   * so the move is written as explicit asm that names r1 for input, launder
   * and output, with r1 declared clobbered. */
  DenseMap<AllocaInst *,Value *> scalars;
  auto frame_scalar=[&](AllocaInst *alloca) -> Value * {
    auto found=scalars.find(alloca);
    if (found!=scalars.end()) return found->second;
    Function *function=alloca->getFunction();
    /* After every alloca of the entry block: the frame's own alloca must be
     * defined before its ptrtoint, and the launder must stay in the entry
     * block. */
    BasicBlock &entry=function->getEntryBlock();
    auto position=entry.begin();
    for (auto iterator=entry.begin();iterator!=entry.end();++iterator)
      if (isa<AllocaInst>(&*iterator)) position=std::next(iterator);
    IRBuilder<> builder(&*position);
    /* The laundering window is the frame's own first word, not a slot of its
     * own: an extra i64 alloca costs 16 bytes of frame (llc rounds the add),
     * and r3 runs at 504 of the 512-byte limit, so a new slot pushed it to
     * 520 and the stock verifier refused it ("invalid write to stack R10
     * off=-520 size=8"). The window is dead at that point -- the simulator's
     * first store has not run yet, and the emulated stack's bytes are
     * uninitialised either way -- and the four accesses below are volatile
     * and adjacent in one block with no call between them, so no use can
     * observe the borrowed word. The loaded bits equal the frame's own
     * ptrtoint exactly: the laundered move keeps the low 32 bits, which are
     * all the 32-bit store writes back. */
    Value *slot=alloca;
    Value *address=builder.CreatePtrToInt(alloca,builder.getInt64Ty(),"frame_address");
    builder.CreateStore(address,slot,true);
    /* The asm takes and returns 64 bits. Narrowing the pointer before the
     * asm is refused ("pointer arithmetic with <<= prohibited"), because a
     * 32-bit value of a stack pointer is built by shifting it; the asm output
     * is a scalar, so narrowing it afterwards is ordinary scalar arithmetic. */
    auto *signature=FunctionType::get(builder.getInt64Ty(),{builder.getInt64Ty()},false);
    auto *launder=InlineAsm::get(signature,"r1 = $1\012w1 = w1\012$0 = r1","=r,r,~{r1}",true);
    auto *low=builder.CreateCall(launder,{address});
    builder.CreateStore(builder.CreateTrunc(low,builder.getInt32Ty()),slot,true);
    auto *scalar=builder.CreateLoad(builder.getInt64Ty(),slot,true,"frame_scalar");
    scalars.insert({alloca,scalar});
    return scalar;
  };
  /* The same value's bits without the frame's pointer type. */
  auto scalar_of_frame=[&](Value *frame,Instruction *site) -> Value * {
    int64_t offset;AllocaInst *alloca=nullptr;
    if (!frame_offset(frame,offset,&alloca) || !alloca) return frame;
    Value *scalar=frame_scalar(alloca);
    if (!offset) return scalar;
    IRBuilder<> builder(site);builder.SetCurrentDebugLocation(site->getDebugLoc());
    return builder.CreateAdd(scalar,ConstantInt::get(scalar->getType(),offset),"frame_scalar_offset");
  };
  /* The verifier merges a PHI's register class over its arms, so a PHI is a
   * pointer when some arm is one; the arms that are still being merged
   * contribute nothing new (r11's minuend is the loop induction value
   * "%6214 = phi i64 [ %6209 = add i64 map_bits, 3992 ], [ %6476 = ... %6214 ]",
   * i.e. its own second arm). The simulator's lanes are the frame's
   * ptrtoint or a helper's returned pointer plus constant offsets, so every
   * minuend that reaches the subtraction as map_value is found this way (r5:
   * "%10122 = phi i64 [ %10119 = add i64 %10100, ptrtoint(ptr %10051) ], ..."). */
  SmallPtrSet<Value *,16> visiting;
  std::function<bool(Value *)> pointer_lane=[&](Value *value) {
    if (pointer_bits(value)) return true;
    if (!visiting.insert(value).second) return false;
    bool found=false;
    if (auto *phi=dyn_cast<PHINode>(value)) {
      for (Value *incoming:phi->incoming_values())
        if (pointer_lane(incoming)) { found=true; break; }
    } else if (auto *select=dyn_cast<SelectInst>(value)) {
      found=pointer_lane(select->getTrueValue()) || pointer_lane(select->getFalseValue());
    } else if (auto *operation=dyn_cast<Operator>(value)) {
      auto opcode=operation->getOpcode();
      if (opcode==Instruction::Add || opcode==Instruction::Sub)
        for (Value *operand:operation->operands())
          if (!isa<ConstantInt>(operand) && pointer_lane(operand)) { found=true; break; }
    }
    visiting.erase(value);
    return found;
  };
  /* A pointer-typed minuend is refused just as a frame operand is:
   * "math between map_value pointer and register with unbounded min value is
   * not allowed" (check_reg_sane_offset, verifier.c), and neither masking
   * nor bounding the partner helps, because the kernel reads the laundered
   * partner back as a full-width value (rows in
   * kprog/results/pointer-launder-20261122). What it accepts is the
   * minuend's own bits after the same borrow-the-frame-word round trip
   * frame_scalar uses: 64-bit store, "w1 = w1", 32-bit store, 64-bit load
   * (probe /tmp/ptrsub3.py "launder", loaded through the real kernel).
   * The word is saved and restored because, unlike the entry-block launder,
   * the emulated stack may already hold live bytes at the site. */
  auto launder_bits=[&](Value *value,Instruction *site,AllocaInst *alloca) -> Value * {
    IRBuilder<> builder(site);builder.SetCurrentDebugLocation(site->getDebugLoc());
    auto *i64=builder.getInt64Ty();
    auto *saved=builder.CreateLoad(i64,alloca,true,"launder_saved");
    builder.CreateStore(value,alloca,true);
    auto *signature=FunctionType::get(i64,{i64},false);
    auto *launder=InlineAsm::get(signature,"r1 = $1\012w1 = w1\012$0 = r1","=r,r,~{r1}",true);
    auto *low=builder.CreateCall(launder,{value});
    builder.CreateStore(builder.CreateTrunc(low,builder.getInt32Ty()),alloca,true);
    auto *bits=builder.CreateLoad(i64,alloca,true,"pointer_bits_scalar");
    builder.CreateStore(saved,alloca,true);
    return bits;
  };
  SmallVector<BinaryOperator *,16> outers;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *outer=dyn_cast<BinaryOperator>(&instruction);
    if (!outer || outer->getOpcode()!=Instruction::Sub ||
        !outer->getType()->isIntegerTy(64)) continue;
    /* After anchor_pointer_differences the difference is the tied asm. */
    auto *inner=dyn_cast<BinaryOperator>(outer->getOperand(1));
    auto *inner_call=dyn_cast<CallInst>(outer->getOperand(1));
    if (inner_call) {
      auto *assembly=dyn_cast<InlineAsm>(inner_call->getCalledOperand());
      if (!assembly || inner_call->arg_size()!=2 ||
          assembly->getAsmString()!="$0 -= $2") continue;
      const bool left=pointer_bits(inner_call->getArgOperand(0));
      const bool right=pointer_bits(inner_call->getArgOperand(1));
      /* The refused operand is the frame itself: ptrtoint of an alloca. A
       * plain register-valued pointer is a legal difference partner. */
      const bool stack_left=stack_pointer(inner_call->getArgOperand(0));
      const bool stack_right=stack_pointer(inner_call->getArgOperand(1));
      if (stack_left==stack_right || pointer_bits(outer->getOperand(0))) continue;
      outers.push_back(outer);
      continue;
    }
    if (!inner || inner->getOpcode()!=Instruction::Sub || !inner->hasOneUse() ||
        !inner->getType()->isIntegerTy(64)) continue;
    // inner = scalar - pointer, exactly one side pointer-derived.
    const bool left=pointer_bits(inner->getOperand(0));
    const bool right=pointer_bits(inner->getOperand(1));
    if (left==right) continue;
    if (pointer_bits(outer->getOperand(0))) continue;   // A must be scalar
    outers.push_back(outer);
  }
  for (auto *outer:outers) {
    Value *inner=outer->getOperand(1);
    Value *scalar_value=nullptr;Value *pointer_value=nullptr;Instruction *dead=nullptr;
    if (auto *inner_call=dyn_cast<CallInst>(inner)) {
      scalar_value=inner_call->getArgOperand(0);pointer_value=inner_call->getArgOperand(1);
      /* The stack pointer is the side that must leave the subtraction. */
      if (stack_pointer(scalar_value)) std::swap(scalar_value,pointer_value);
      dead=inner_call;
    } else {
      auto *inner_operator=cast<BinaryOperator>(inner);
      const bool pointer_left=stack_pointer(inner_operator->getOperand(0));
      pointer_value=pointer_left?inner_operator->getOperand(0):inner_operator->getOperand(1);
      scalar_value=pointer_left?inner_operator->getOperand(1):inner_operator->getOperand(0);
      dead=inner_operator;
    }
    IRBuilder<> builder(outer);builder.SetCurrentDebugLocation(outer->getDebugLoc());
    /* A - (s - p) = (A - s) + p, integer-identical in the 64-bit domain. */
    Value *scalar_difference=builder.CreateSub(outer->getOperand(0),scalar_value,"scalar_difference");
    Value *sum=builder.CreateAdd(scalar_difference,scalar_of_frame(pointer_value,outer),"scalar_plus_pointer");
    sum->takeName(outer);
    outer->replaceAllUsesWith(sum);outer->eraseFromParent();
    if (dead->use_empty()) dead->eraseFromParent();
  }
  /* The direct form: the frame is the subtrahend, and
   * anchor_pointer_differences skipped it because only one side is
   * pointer-derived. Keep the subtraction, replace its frame operand. */
  SmallVector<BinaryOperator *,16> directs;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *outer=dyn_cast<BinaryOperator>(&instruction);
    if (!outer || outer->getOpcode()!=Instruction::Sub ||
        !outer->getType()->isIntegerTy(64)) continue;
    if (!stack_pointer(outer->getOperand(1))) continue;
    directs.push_back(outer);
  }
  for (auto *outer:directs) {
    Value *frame=outer->getOperand(1);
    int64_t offset;AllocaInst *alloca=nullptr;
    frame_offset(frame,offset,&alloca);
    Value *scalar=scalar_of_frame(frame,outer);
    if (scalar!=frame) outer->setOperand(1,scalar);
    /* The minuend keeps map_value bits through the pass; laundering the
     * frame alone still asks the verifier to subtract from a pointer. */
    Value *minuend=outer->getOperand(0);
    if (alloca && pointer_lane(minuend) && !stack_pointer(minuend))
      outer->setOperand(0,launder_bits(minuend,outer,alloca));
  }
  /* The anchored differences that remain carry their operands as opaque
   * scalars to the runtime, but the operand list still names the frame, so
   * the backend emits the register pair the verifier refuses. Launder it. */
  unsigned anchored=0;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *call=dyn_cast<CallInst>(&instruction);
    if (!call) continue;
    auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
    if (!assembly || call->arg_size()!=2 || assembly->getAsmString()!="$0 -= $2") continue;
    bool changed=false;
    int64_t offset;AllocaInst *alloca=nullptr;
    frame_offset(call->getArgOperand(1),offset,&alloca);
    for (unsigned index=0;index<2;++index) {
      Value *operand=call->getArgOperand(index);
      if (!stack_pointer(operand)) continue;
      call->setArgOperand(index,scalar_of_frame(operand,call));changed=true;
    }
    Value *minuend=call->getArgOperand(0);
    if (alloca && pointer_lane(minuend) && !stack_pointer(minuend)) {
      call->setArgOperand(0,launder_bits(minuend,call,alloca));changed=true;
    }
    if (changed) ++anchored;
  }
  return outers.size()+directs.size()+anchored;
}
static Value *origin(Value *value,bool keep_freeze=false) {
  while (true) {
    if (auto *extension=dyn_cast<ZExtInst>(value)) { value=extension->getOperand(0); continue; }
    // Kernel context fields supply defined bits; a freeze preserves the
    // identity that the former tied register template already exposed here.
    if (auto *freeze=dyn_cast<FreezeInst>(value)) {
      if (keep_freeze) return value;
      value=freeze->getOperand(0); continue;
    }
    if (auto *call=dyn_cast<CallInst>(value))
      if (auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand()))
        if (tied_identity(call,assembly) ||
            (assembly->getAsmString()=="$0 = $0" &&
             assembly->getConstraintString()=="=w,0" && call->arg_size()==1 &&
             call->getType()->isIntegerTy(32) &&
             call->getArgOperand(0)->getType()==call->getType() &&
             !assembly->isAlignStack() && !assembly->canThrow())) {
          value=call->getArgOperand(0); continue;
        }
    return value;
  }
}
static bool kernel_context_cast(CallBase *call) {
  auto *function=call->getCalledFunction();
  return function && function->getName()=="bpf_cast_to_kern_ctx" &&
      function->isDeclaration() && function->getSection()==".ksyms" && call->arg_size()==1;
}
static bool field(Value *value,Function &function,int64_t offset,bool kernel=false,Instruction **read=nullptr) {
  value=origin(value);
  // The simulator's u32 memory template returns a wide register, truncated
  // at its original native instruction. Other truncations stay opaque.
  if (auto *truncate=dyn_cast<TruncInst>(value))
    if (truncate->getType()->isIntegerTy(32)) value=origin(truncate->getOperand(0));
  Value *address=nullptr;ConstantInt *displacement=nullptr;
  if (auto *load=dyn_cast<LoadInst>(value)) {
    if (!load->getType()->isIntegerTy(32)) return false;
    address=load->getPointerOperand();
  } else if (auto *call=dyn_cast<CallInst>(value)) {
    auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
    if (!assembly || !call->getType()->isIntegerTy(64)) return false;
    if (call->arg_size()==1 && assembly->getAsmString()=="$0 = *(u32 *)($1 + 0)" &&
        assembly->getConstraintString()=="=r,r,~{memory}") {
      // The simulator's fixed-displacement u32 read: the displacement is
      // already folded into the address as inttoptr(ptrtoint(base) + C).
      address=call->getArgOperand(0);
    } else {
      if (call->arg_size()!=2 ||
          assembly->getAsmString()!="$0 = *(u32 *)($1 + $2)" ||
          assembly->getConstraintString()!="=r,r,i,~{memory}") return false;
      address=call->getArgOperand(0);
      displacement=dyn_cast<ConstantInt>(call->getArgOperand(1));
      if (!displacement) return false;
    }
  } else return false;
  if (!address->getType()->isPointerTy()) return false;
  int64_t actual=0;
  // inttoptr(ptrtoint(base) + C) names the same address as base + C.
  if (auto *cast=dyn_cast<IntToPtrInst>(origin(address))) {
    Value *integer=cast->getOperand(0);int64_t extra=0;
    if (auto *add=dyn_cast<BinaryOperator>(integer))
      if (add->getOpcode()==Instruction::Add)
        if (auto *constant=dyn_cast<ConstantInt>(add->getOperand(1)))
          { extra=constant->getSExtValue();integer=add->getOperand(0); }
    if (auto *pointer=dyn_cast<PtrToIntInst>(integer)) { address=pointer->getOperand(0);actual=extra; }
  }
  int64_t folded=actual;actual=0;
  auto *base=origin(GetPointerBaseWithConstantOffset(origin(address),actual,function.getParent()->getDataLayout()));
  actual+=folded;
  if (kernel) {
    auto *cast=dyn_cast<CallInst>(base);
    if (!cast || !kernel_context_cast(cast)) return false;
    base=origin(cast->getArgOperand(0));
  }
  APInt total(64,actual);
  if (displacement) total+=displacement->getValue().sextOrTrunc(64);
  bool matches=base==function.getArg(0) && total==APInt(64,offset);
  if (matches && read) *read=cast<Instruction>(value);
  return matches;
}
// The TC converter maps cb and tc_classid stores into sk_buff.cb. These
// exact templates preserve data, len and data_len; crossing stores keep
// their freshness barrier.
static bool skb_cb_store(CallBase *call,InlineAsm *assembly) {
  auto *function=call->getFunction();auto section=function->getSection();
  if (section!="classifier" && section!="tc" && !section.starts_with("tc/") &&
      !section.starts_with("cgroup_skb/")) return false;
  if (call->arg_size()==2 && call->getType()->isVoidTy() &&
      assembly->getConstraintString()=="r,r,~{memory}" &&
      assembly->getAsmString()=="*(u32 *)($0 + "+std::to_string(offsetof(__sk_buff,tc_classid))+") = $1" &&
      origin(call->getArgOperand(0))==function->getArg(0) &&
      call->getArgOperand(1)->getType()->isIntegerTy(64) &&
      !assembly->isAlignStack() && !assembly->canThrow()) return true;
  if (call->arg_size()<3) return false;
  unsigned bytes=call->arg_size()-2;
  if (bytes!=1 && bytes!=2 && bytes!=4 && bytes!=8) return false;
  std::string text="$0 = $2",constraints="=&r,r,r";
  for (unsigned byte=0;byte<bytes;++byte) {
    if (byte) text+="\n$0 >>= 8";
    text+="\n*(u8 *)($1 + $"+std::to_string(byte+3)+") = $0";
    constraints+=",i";
  }
  constraints+=",~{memory}";
  if (!call->getType()->isIntegerTy(64) ||
      assembly->getConstraintString()!=constraints || assembly->getAsmString()!=text ||
      origin(call->getArgOperand(0))!=function->getArg(0) ||
      !call->getArgOperand(1)->getType()->isIntegerTy(64) ||
      assembly->isAlignStack() || assembly->canThrow()) return false;
  for (unsigned index=2;index<bytes+2;++index) {
    auto *offset=dyn_cast<ConstantInt>(call->getArgOperand(index));
    if (!offset || offset->getValue().getActiveBits()>64 ||
        offset->getZExtValue()<offsetof(__sk_buff,cb) ||
        offset->getZExtValue()>=offsetof(__sk_buff,cb)+sizeof(__sk_buff::cb)) return false;
  }
  return true;
}
// Bytewise CB reads are the exact inverse templates: 1/2/4/8 context byte
// loads joined with shifts, inside the public CB array. They write only the
// two private outputs and cannot change the skb or its packet pointers.
static bool skb_cb_read(CallBase *call,InlineAsm *assembly) {
  auto *function=call->getFunction();auto section=function->getSection();
  if (section!="classifier" && section!="tc" && !section.starts_with("tc/") &&
      !section.starts_with("cgroup_skb/")) return false;
  if (call->arg_size()<2) return false;
  unsigned bytes=call->arg_size()-1;
  if (bytes!=1 && bytes!=2 && bytes!=4 && bytes!=8) return false;
  std::string text="$0 = *(u8 *)($2 + $3)",constraints="=&r,=&r,r";
  for (unsigned byte=0;byte<bytes;++byte) {
    if (byte) text+="\n$1 = *(u8 *)($2 + $"+std::to_string(byte+3)+")\n$1 <<= "+
        std::to_string(8*byte)+"\n$0 |= $1";
    constraints+=",i";
  }
  constraints+=",~{memory}";
  auto *result=dyn_cast<StructType>(call->getType());
  if (!result || result->getNumElements()!=2 || !result->getElementType(0)->isIntegerTy(64) ||
      !result->getElementType(1)->isIntegerTy(64) ||
      assembly->getConstraintString()!=constraints || assembly->getAsmString()!=text ||
      origin(call->getArgOperand(0))!=function->getArg(0) ||
      assembly->isAlignStack() || assembly->canThrow()) return false;
  for (unsigned index=1;index<=bytes;++index) {
    auto *offset=dyn_cast<ConstantInt>(call->getArgOperand(index));
    if (!offset || offset->getValue().getActiveBits()>64 ||
        offset->getZExtValue()<offsetof(__sk_buff,cb) ||
        offset->getZExtValue()>=offsetof(__sk_buff,cb)+sizeof(__sk_buff::cb)) return false;
  }
  return true;
}
// A fresh public packet span equals the captured head length only while no
// intervening operation can mutate the skb. Walk every predecessor path back
// to each field read, including loop backedges; private stores are irrelevant.
static bool current_headlen(Instruction *read,Instruction *compare) {
  SmallVector<std::pair<BasicBlock *,Instruction *>,16> pending{{compare->getParent(),compare}};
  SmallPtrSet<BasicBlock *,32> visited;
  while (!pending.empty()) {
    auto [block,limit]=pending.pop_back_val();
    if (!limit && !visited.insert(block).second) continue;
    auto it=limit?limit->getIterator():block->end();bool reached=false;
    while (it!=block->begin()) {
      auto &instruction=*--it;
      if (&instruction==read) { reached=true;break; }
      if (!instruction.mayWriteToMemory()) continue;
      // The private input marker supplies a choice and preserves skb state.
      if (auto *load=dyn_cast<LoadInst>(&instruction)) {
        auto *global=dyn_cast<GlobalVariable>(load->getPointerOperand());
        if (load->isVolatile() && !load->isAtomic() && load->getType()->isIntegerTy(64) &&
            global && global->isDeclaration() && global->getName()=="kprog_unspecified_input" &&
            global->getSection()==".ksyms") continue;
      }
      Value *private_address=nullptr;
      if (auto *store=dyn_cast<StoreInst>(&instruction)) private_address=store->getPointerOperand();
      if (auto *load=dyn_cast<LoadInst>(&instruction))
        if (!load->isAtomic()) private_address=load->getPointerOperand();
      if (private_address) {
        auto *object=getUnderlyingObject(private_address);
        if (isa<AllocaInst>(object)) continue;
        // Both simulators place their private stack bytes in this map.
        // A locally defined arena cannot alias the entry's SKB context.
        if (auto *global=dyn_cast<GlobalVariable>(object))
          if (global->hasLocalLinkage() && !global->isDeclaration() &&
              global->getSection()==".bss.kprog_stack") continue;
      }
      if (auto *call=dyn_cast<CallBase>(&instruction)) {
        if (call->onlyReadsMemory() || kernel_context_cast(call)) continue;
        // map_lookup_elem reads its key and only affects map-internal state;
        // it cannot modify an SKB or invalidate packet pointers. Its ordinary
        // helper schema was checked by describe_helper_memory above.
        if (auto *target=dyn_cast<ConstantExpr>(call->getCalledOperand()))
          if (target->getOpcode()==Instruction::IntToPtr)
            if (auto *number=dyn_cast<ConstantInt>(target->getOperand(0)))
              if (number->getValue().getActiveBits()<=32 &&
                  number->getZExtValue()==BPF_FUNC_map_lookup_elem &&
                  call->arg_size()==2 &&
                  call->paramHasAttr(1,Attribute::ReadOnly) &&
                  call->paramHasAttr(1,Attribute::NoCapture)) continue;
        if (auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand())) {
          auto text=assembly->getAsmString();
          // The exact private-ISA unspecified-input marker supplies a scalar
          // choice; it neither writes the SKB nor invalidates packet pointers.
          if (text==".8byte ${1:c}" && assembly->getConstraintString()=="={r0},i" &&
              call->arg_size()==1 && call->getType()->isIntegerTy(64) &&
              !assembly->isAlignStack() && !assembly->canThrow())
            if (auto *word=dyn_cast<ConstantInt>(call->getArgOperand(0)))
              if (word->getType()->isIntegerTy(64) && word->getZExtValue()==
                  (uint64_t(NATIVE_LAB_INPUT_ABI)<<32 | NATIVE_LAB_INPUT_UNSPECIFIED<<16 |
                   NATIVE_LAB_INPUT_SRC<<12 | BPF_ALU64 | BPF_MOV | BPF_K)) continue;
          // The lane mask emitted by carry_low_word_comparisons changes
          // only its result register and leaves the captured SKB current.
          if (text=="$0 &= $2" && assembly->getConstraintString()=="=r,0,i" &&
              call->arg_size()==2 && call->getType()->isIntegerTy(64) &&
              call->getArgOperand(0)->getType()==call->getType() &&
              isa<ConstantInt>(call->getArgOperand(1)) &&
              call->getArgOperand(1)->getType()==call->getType() &&
              !assembly->isAlignStack() && !assembly->canThrow()) continue;
          if (tied_identity(call,assembly) || skb_cb_store(call,assembly) ||
              skb_cb_read(call,assembly) || (text=="$0 = $0" && assembly->getConstraintString()=="=w,0") ||
              (assembly->getConstraintString()=="=r,r,i,~{memory}" &&
               (text=="$0 = *(u8 *)($1 + $2)" || text=="$0 = *(u16 *)($1 + $2)" ||
                text=="$0 = *(u32 *)($1 + $2)" || text=="$0 = *(u64 *)($1 + $2)")) ||
              // The fixed-displacement read: the address is already formed and
              // the asm writes only its result register.
              (assembly->getConstraintString()=="=r,r,~{memory}" && call->arg_size()==1 &&
               call->getType()->isIntegerTy(64) &&
               (text=="$0 = *(u8 *)($1 + 0)" || text=="$0 = *(u16 *)($1 + 0)" ||
                text=="$0 = *(u32 *)($1 + 0)" || text=="$0 = *(u64 *)($1 + 0)"))) continue;
        }
      }
      return false;
    }
    if (reached) continue;
    if (pred_empty(block)) return false;
    for (auto *parent:predecessors(block)) pending.emplace_back(parent,nullptr);
  }
  return true;
}
// The simulator can carry u32 headlen in a wide register, with a low-u32
// mask, or with a bit-clearing mask exposed by software condition flags.
// An exact endpoint needs all low 32 bits. An unsigned lower-bound test may
// use any constant AND mask: (headlen & mask) never exceeds headlen. Its
// original masked predicate remains in place when bounds are exposed.
static BinaryOperator *skb_headlen_difference(Value *value,Function &function,
    Instruction **length_read,Instruction **nonlinear_read,bool lower_bound=false) {
  value=origin(value);
  if (auto *truncate=dyn_cast<TruncInst>(value))
    if (truncate->getType()->isIntegerTy(32)) value=origin(truncate->getOperand(0));
  if (auto *mask=dyn_cast<BinaryOperator>(value))
    if (mask->getOpcode()==Instruction::And) {
      auto *constant=dyn_cast<ConstantInt>(mask->getOperand(1));unsigned side=0;
      if (!constant) { constant=dyn_cast<ConstantInt>(mask->getOperand(0));side=1; }
      if (!constant || (!lower_bound &&
          constant->getValue().zextOrTrunc(64)!=APInt(64,0xffffffff) &&
          !constant->isMinusOne())) return nullptr;
      value=origin(mask->getOperand(side));
    }
  auto *difference=dyn_cast<BinaryOperator>(value);
  if (!difference || difference->getOpcode()!=Instruction::Sub ||
      (!difference->getType()->isIntegerTy(32) && !difference->getType()->isIntegerTy(64)) ||
      !field(difference->getOperand(0),function,112,true,length_read) ||
      !field(difference->getOperand(1),function,116,true,nonlinear_read)) return nullptr;
  return difference;
}
// Native SKB programs also form data_end explicitly as data + headlen.
// Preserve that exact endpoint identity, rather than leaving an unbounded
// packet-plus-scalar register where the verifier expects a packet-end value.
// All three captures must still describe the same current SKB state.
static unsigned canonical_skb_packet_ends(Module &module) {
  unsigned count=0;
  for (auto &function:module) {
    if (function.isDeclaration() || function.arg_empty()) continue;
    auto section=function.getSection();
    if (section!="classifier" && section!="tc" && !section.starts_with("tc/") &&
        !section.starts_with("cgroup_skb/")) continue;
    SmallVector<BinaryOperator *,16> additions;
    for (auto &instruction:instructions(function))
      if (auto *add=dyn_cast<BinaryOperator>(&instruction))
        if (add->getOpcode()==Instruction::Add && add->getType()->isIntegerTy(64))
          additions.push_back(add);
    for (auto *add:additions) for (unsigned side=0;side<2;++side) {
      Instruction *data_read=nullptr,*length_read=nullptr,*nonlinear_read=nullptr;
      if (!field(add->getOperand(side),function,offsetof(__sk_buff,data),false,&data_read) ||
          !skb_headlen_difference(add->getOperand(1-side),function,&length_read,&nonlinear_read) ||
          !current_headlen(data_read,add) || !current_headlen(length_read,add) ||
          !current_headlen(nonlinear_read,add)) continue;
      IRBuilder<> builder(add);builder.SetCurrentDebugLocation(add->getDebugLoc());
      auto *wide=Type::getInt64Ty(module.getContext());
      auto *signature=FunctionType::get(wide,{function.getArg(0)->getType(),wide},false);
      auto *operation=InlineAsm::get(signature,"$0 = *(u32 *)($1 + $2)","=r,r,i,~{memory}",true);
      auto *end=builder.CreateCall(operation,{function.getArg(0),
          ConstantInt::get(wide,offsetof(__sk_buff,data_end))},"native_packet_end");
      add->replaceAllUsesWith(end);add->eraseFromParent();++count;break;
    }
  }
  return count;
}
// Context data reloads produce fresh verifier packet registers. Keep every
// original read (including its ordering effect), but share the proven equal
// SSA value while no context write can intervene. Bounds then describe the
// value used by the access instead of a discarded earlier packet register.
static unsigned reuse_packet_data_values(Module &module) {
  unsigned count=0;
  for (auto &function:module) {
    if (function.isDeclaration() || function.arg_empty() ||
        !function.getArg(0)->getType()->isPointerTy()) continue;
    auto section=function.getSection();int64_t data;
    if (section=="xdp" || section.starts_with("xdp/")) data=offsetof(xdp_md,data);
    else if (section=="classifier" || section=="tc" || section.starts_with("tc/") ||
             section.starts_with("cgroup_skb/")) data=offsetof(__sk_buff,data);
    else continue;
    SmallVector<CallInst *,16> reads,representatives;
    for (auto &instruction:instructions(function)) {
      auto *call=dyn_cast<CallInst>(&instruction);
      auto *assembly=call?dyn_cast<InlineAsm>(call->getCalledOperand()):nullptr;
      // A tied identity may carry a value captured before a context write;
      // only an actual field read can start a fresh interval.
      if (assembly && assembly->getAsmString()=="$0 = *(u32 *)($1 + $2)" &&
          assembly->getConstraintString()=="=r,r,i,~{memory}" &&
          call->getType()->isIntegerTy(64) && field(call,function,data)) reads.push_back(call);
    }
    for (auto *read:reads) {
      bool reused=false;
      for (auto *source:representatives) if (current_headlen(source,read)) {
        if (!read->use_empty()) { read->replaceAllUsesWith(source);++count; }
        reused=true;break;
      }
      if (!reused) representatives.push_back(read);
    }
  }
  return count;
}
// A packet address with one unknown scalar bit denotes exactly two offsets.
// Keep P's selection on the read, so each selected access retains the packet
// base's established range. Exactly one read occurs, at the original address.
static unsigned split_finite_packet_reads(Module &module) {
  // LLVM cannot infer the bits carried through the interpreter's tied
  // register templates. Transfer those bits at their original widths; keep
  // freeze and other operations under LLVM's ordinary analysis.
  DenseMap<Value *,KnownBits> known;
  std::function<KnownBits(Value *)> scalar_bits=[&](Value *value) {
    if (auto found=known.find(value);found!=known.end()) return found->second;
    KnownBits bits=computeKnownBits(value,module.getDataLayout());
    known.insert({value,KnownBits(bits.getBitWidth())});
    if (auto *call=dyn_cast<CallInst>(value)) {
      auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
      if (assembly && !assembly->isAlignStack() && !assembly->canThrow() &&
          (tied_identity(call,assembly) ||
           (assembly->getAsmString()=="$0 = $0" &&
            assembly->getConstraintString()=="=w,0" && call->arg_size()==1 &&
            call->getType()->isIntegerTy(32) &&
            call->getType()==call->getArgOperand(0)->getType())))
        bits=scalar_bits(call->getArgOperand(0));
    } else if (auto *cast=dyn_cast<CastInst>(value)) {
      if (isa<ZExtInst>(cast))
        bits=scalar_bits(cast->getOperand(0)).zext(bits.getBitWidth());
      else if (isa<TruncInst>(cast))
        bits=scalar_bits(cast->getOperand(0)).trunc(bits.getBitWidth());
    } else if (auto *phi=dyn_cast<PHINode>(value)) {
      bits=scalar_bits(phi->getIncomingValue(0));
      for (unsigned i=1;i<phi->getNumIncomingValues();++i) {
        auto incoming=scalar_bits(phi->getIncomingValue(i));
        bits.Zero&=incoming.Zero;bits.One&=incoming.One;
      }
    } else if (auto *binary=dyn_cast<BinaryOperator>(value)) {
      if (binary->getOpcode()==Instruction::And)
        bits=scalar_bits(binary->getOperand(0))&scalar_bits(binary->getOperand(1));
      else if (binary->getOpcode()==Instruction::Xor)
        bits=scalar_bits(binary->getOperand(0))^scalar_bits(binary->getOperand(1));
      else if (binary->getOpcode()==Instruction::Or)
        bits=scalar_bits(binary->getOperand(0))|scalar_bits(binary->getOperand(1));
      else if (binary->getOpcode()==Instruction::Shl)
        bits=KnownBits::shl(scalar_bits(binary->getOperand(0)),
                            scalar_bits(binary->getOperand(1)));
    }
    known[value]=bits;return bits;
  };
  SmallVector<CallInst *,16> reads;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *call=dyn_cast<CallInst>(&instruction);
    auto *assembly=call?dyn_cast<InlineAsm>(call->getCalledOperand()):nullptr;
    if (!assembly || call->arg_size()!=1 || !call->getType()->isIntegerTy(64) ||
        assembly->getConstraintString()!="=r,r,~{memory}" ||
        assembly->isAlignStack() || assembly->canThrow()) continue;
    for (unsigned width:{8,16,32,64})
      if (assembly->getAsmString()=="$0 = *(u"+std::to_string(width)+" *)($1 + 0)")
        reads.push_back(call);
  }
  unsigned count=0;
  for (auto *read:reads) {
    auto &function=*read->getFunction();
    if (function.arg_empty()) continue;
    auto section=function.getSection();int64_t data;
    if (section=="xdp" || section.starts_with("xdp/")) data=offsetof(xdp_md,data);
    else if (section=="tc" || section=="classifier" || section.starts_with("tc/") ||
             section.starts_with("cgroup_skb/")) data=offsetof(__sk_buff,data);
    else continue;
    Value *base=nullptr,*choice=nullptr;
    APInt fixed(64,0),low(64,0),high(64,0);
    std::function<bool(Value *)> parts=[&](Value *value) {
      if (value->getType()->isIntegerTy(64) && field(value,function,data)) {
        if (base) return false;
        base=value;return true;
      }
      if (auto *call=dyn_cast<CallInst>(value))
        if (auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand()))
          if (tied_identity(call,assembly) && !assembly->isAlignStack() &&
              !assembly->canThrow()) return parts(call->getArgOperand(0));
      if (auto *cast=dyn_cast<CastInst>(value))
        if (isa<IntToPtrInst,PtrToIntInst>(cast)) return parts(cast->getOperand(0));
      if (auto *constant=dyn_cast<ConstantInt>(value)) {
        fixed+=constant->getValue().zextOrTrunc(64);return true;
      }
      if (auto *add=dyn_cast<BinaryOperator>(value))
        if (add->getOpcode()==Instruction::Add)
          return parts(add->getOperand(0)) && parts(add->getOperand(1));
      if (auto *call=dyn_cast<CallInst>(value)) {
        auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
        if (assembly && assembly->getAsmString()=="$0 += $1" &&
            assembly->getConstraintString()=="=r,r,0" && call->arg_size()==2 &&
            !assembly->isAlignStack() && !assembly->canThrow() &&
            call->getType()->isIntegerTy(64) &&
            call->getArgOperand(0)->getType()->isIntegerTy(64) &&
            call->getArgOperand(1)->getType()->isIntegerTy(64))
          return parts(call->getArgOperand(0)) && parts(call->getArgOperand(1));
      }
      if (choice || !value->getType()->isIntegerTy() ||
          value->getType()->getIntegerBitWidth()>64) return false;
      auto bits=scalar_bits(value);
      if ((bits.Zero|bits.One).popcount()!=bits.getBitWidth()-1) return false;
      choice=value;low=bits.getMinValue().zextOrTrunc(64);
      high=bits.getMaxValue().zextOrTrunc(64);return true;
    };
    if (!parts(read->getArgOperand(0)) || !base || !choice) continue;
    low+=fixed;high+=fixed;
    if (!low.isSignedIntN(16) || !high.isSignedIntN(16)) continue;
    IRBuilder<> builder(read);builder.SetCurrentDebugLocation(read->getDebugLoc());
    auto *wide=builder.getInt64Ty();
    auto *signature=FunctionType::get(wide,{wide,wide,wide,wide,wide},false);
    auto *original=cast<InlineAsm>(read->getCalledOperand());
    auto text=original->getAsmString();
    auto width=text.substr(8,text.find(" *)")-8);
    auto *operation=InlineAsm::get(signature,
        "if $2 == $3 goto +2\n$0 = *(u"+width+" *)($1 + $5)\ngoto +1\n$0 = *(u"+width+" *)($1 + $4)",
        "=&r,r,r,i,i,i,~{memory}",true);
    auto *selected=builder.CreateCall(operation,{base,builder.CreateZExtOrTrunc(choice,wide),
        ConstantInt::get(wide,low-fixed),ConstantInt::get(wide,low),ConstantInt::get(wide,high)},
        "finite_packet_read");
    read->replaceAllUsesWith(selected);read->eraseFromParent();++count;
  }
  return count;
}
// Private unknown choices have no observable read effect. Dropping an unused
// choice projects the same possible observable states; live reads stay distinct.
static unsigned remove_unused_private_inputs(Module &module) {
  SmallVector<LoadInst *,16> unused;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *load=dyn_cast<LoadInst>(&instruction);
    if (!load || !load->use_empty() || !load->isVolatile() || load->isAtomic() ||
        !load->getType()->isIntegerTy(64)) continue;
    int64_t offset=0;
    auto *base=GetPointerBaseWithConstantOffset(load->getPointerOperand(),offset,module.getDataLayout());
    auto *global=dyn_cast<GlobalVariable>(base);
    if (offset==0 && global && global->isDeclaration() &&
        global->getName()=="kprog_unspecified_input" && global->getSection()==".ksyms")
      unused.push_back(load);
  }
  for (auto *load:unused) load->eraseFromParent();
  return unused.size();
}
// Variable-location intrinsics have no execution effect. Constant folding of a
// large simulated block can leave millions of adjacent dbg.value instructions;
// LLVM18's getStableDebugLoc scans to the next non-debug instruction for each.
// Keep instruction locations, function/type/global metadata and BTF, but omit
// these variable updates before B machine-code selection. The checked native
// compiler still receives the unchanged original frontend IR.
static unsigned remove_debug_variable_intrinsics(Module &module) {
  unsigned count=0;
  for (auto &function:module) for (auto &block:function)
    for (auto it=block.begin();it!=block.end();) {
      auto &instruction=*it++;
      if (isa<DbgVariableIntrinsic>(instruction)) {
        instruction.eraseFromParent();++count;
      }
    }
  return count;
}
// A PHI incoming value is observed on its own edge. For example, a preserved
// sign flag on a pointer==NULL edge is exactly zero. Fold that expression at
// the PHI so the BPF backend can discard arithmetic on the nullable pointer.
// Other edges retain their original expression and the comparison stays live.
static unsigned fold_equality_edges(Module &module) {
  unsigned count=0;
  const SimplifyQuery query(module.getDataLayout());
  for (auto &function:module) for (auto &block:function) for (auto &phi:block.phis()) {
    for (unsigned index=0;index<phi.getNumIncomingValues();++index) {
      auto *branch=dyn_cast<BranchInst>(phi.getIncomingBlock(index)->getTerminator());
      if (!branch || !branch->isConditional() ||
          branch->getSuccessor(0)==branch->getSuccessor(1)) continue;
      auto *compare=dyn_cast<ICmpInst>(branch->getCondition());
      if (!compare || !compare->isEquality()) continue;
      unsigned edge=compare->getPredicate()==ICmpInst::ICMP_EQ?0:1;
      if (branch->getSuccessor(edge)!=&block) continue;
      Value *value=compare->getOperand(0),*constant=compare->getOperand(1);
      if (isa<Constant>(value)) std::swap(value,constant);
      if (!isa<ConstantInt>(constant) && !isa<ConstantPointerNull>(constant)) continue;
      auto *incoming=phi.getIncomingValue(index);
      auto *folded=simplifyWithOpReplaced(incoming,value,constant,query,false);
      if (folded && isa<Constant>(folded) && folded!=incoming) {
        phi.setIncomingValue(index,folded);++count;
      }
    }
  }
  return count;
}
// On the existing equality edge, (word & mask)==bits identifies those
// bits of the original word too. Preserve that identity explicitly when
// later instructions use another copy of the same simulated register.
static unsigned carry_mask_equalities(Module &module) {
  unsigned count=0;
  auto identity=[](Value *value) {
    while (auto *call=dyn_cast<CallInst>(value)) {
      auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
      if (!assembly || assembly->isAlignStack() || assembly->canThrow() ||
          !(tied_identity(call,assembly) ||
            (assembly->getAsmString()=="$0 = $0" &&
             assembly->getConstraintString()=="=w,0" && call->arg_size()==1 &&
             call->getType()->isIntegerTy(32) &&
             call->getArgOperand(0)->getType()==call->getType()))) break;
      value=call->getArgOperand(0);
    }
    return value;
  };
  for (auto &function:module) {
    if (function.isDeclaration()) continue;
    DominatorTree dominators(function);
    SmallVector<BranchInst *,16> branches;
    for (auto &block:function)
      if (auto *branch=dyn_cast<BranchInst>(block.getTerminator()))
        if (branch->isConditional()) branches.push_back(branch);
    for (auto *branch:branches) {
      auto *compare=dyn_cast<ICmpInst>(branch->getCondition());
      if (!compare || !compare->isEquality() ||
          branch->getSuccessor(0)==branch->getSuccessor(1)) continue;
      auto *edge=branch->getSuccessor(compare->getPredicate()==ICmpInst::ICMP_EQ?0:1);
      if (edge->getSinglePredecessor()!=branch->getParent()) continue;
      auto *masked=dyn_cast<BinaryOperator>(identity(compare->getOperand(0)));
      auto *bits=dyn_cast<ConstantInt>(compare->getOperand(1));
      if (!masked || masked->getOpcode()!=Instruction::And ||
          !masked->getType()->isIntegerTy(32) || !bits) continue;
      auto *mask=dyn_cast<ConstantInt>(masked->getOperand(1));
      if (!mask || !(bits->getValue() & ~mask->getValue()).isZero()) continue;
      auto *word=identity(masked->getOperand(0));
      SmallVector<Use *,16> uses;
      for (auto &instruction:instructions(function)) {
        if (isa<PHINode>(instruction) || isa<DbgInfoIntrinsic>(instruction) ||
            !dominators.dominates(edge,instruction.getParent())) continue;
        for (auto &operand:instruction.operands())
          if (operand->getType()==word->getType() && identity(operand.get())==word)
            uses.push_back(&operand);
      }
      if (uses.empty()) continue;
      auto *type=word->getType();
      auto *signature=FunctionType::get(type,{type,type,type},false);
      auto *operation=InlineAsm::get(signature,"$0 &= $2; $0 |= $3","=w,0,i,i",false);
      IRBuilder<> builder(&*edge->getFirstInsertionPt());
      builder.SetCurrentDebugLocation(compare->getDebugLoc());
      auto *projection=builder.CreateCall(operation,
          {word,ConstantInt::get(type,~mask->getValue()),bits},"masked_word");
      for (auto *use:uses) use->set(projection);
      ++count;
    }
  }
  return count;
}
// Repeated materialization of the same scalar register can leave distinct
// PHIs for its stack-tag and ordinary arms. Compare those exact diamonds;
// the only opaque operation admitted here is their 64-bit modular addition.
static bool same_scalar_diamond(Value *left,Value *right) {
  left=origin(left,true);right=origin(right,true);
  if (left==right) return true;
  auto diamond=[](Value *value,Value *&condition,Value *&yes,Value *&no) {
    auto *phi=dyn_cast<PHINode>(value);
    if (!phi || phi->getNumIncomingValues()!=2) return false;
    for (unsigned i=0;i<2;++i) {
      auto *head=phi->getIncomingBlock(i);
      auto *arm=phi->getIncomingBlock(1-i);
      auto *branch=dyn_cast<BranchInst>(head->getTerminator());
      if (!branch || !branch->isConditional() ||
          branch->getSuccessor(0)==branch->getSuccessor(1) ||
          arm->getSinglePredecessor()!=head ||
          arm->getSingleSuccessor()!=phi->getParent()) continue;
      if (branch->getSuccessor(0)==arm && branch->getSuccessor(1)==phi->getParent()) {
        condition=branch->getCondition();yes=phi->getIncomingValue(1-i);no=phi->getIncomingValue(i);
        return true;
      }
      if (branch->getSuccessor(1)==arm && branch->getSuccessor(0)==phi->getParent()) {
        condition=branch->getCondition();yes=phi->getIncomingValue(i);no=phi->getIncomingValue(1-i);
        return true;
      }
    }
    return false;
  };
  auto same=[](Value *a,Value *b) {
    if (a==b) return true;
    auto *ac=dyn_cast<CallInst>(a),*bc=dyn_cast<CallInst>(b);
    auto *aa=ac?dyn_cast<InlineAsm>(ac->getCalledOperand()):nullptr;
    auto *ba=bc?dyn_cast<InlineAsm>(bc->getCalledOperand()):nullptr;
    if (!aa || !ba || aa!=ba || aa->getAsmString()!="$0 += $1" ||
        aa->getConstraintString()!="=r,r,0" || aa->isAlignStack() || aa->canThrow() ||
        ac->arg_size()!=2 || bc->arg_size()!=2 || !ac->getType()->isIntegerTy(64) ||
        ac->getType()!=bc->getType()) return false;
    return origin(ac->getArgOperand(0),true)==origin(bc->getArgOperand(0),true) &&
           origin(ac->getArgOperand(1),true)==origin(bc->getArgOperand(1),true);
  };
  Value *lc,*ly,*ln,*rc,*ry,*rn;
  return diamond(left,lc,ly,ln) && diamond(right,rc,ry,rn) &&
      lc==rc && same(ly,ry) && same(ln,rn);
}
// Reuse a compared low word in dominated low-word views. Upper native bits
// are preserved at every consumer that can observe them.
static unsigned reuse_guarded_low_words(Module &module) {
  unsigned count=0;
  for (auto &function:module) {
    if (function.isDeclaration()) continue;
    DominatorTree dominators(function);
    SmallVector<ICmpInst *,16> compares;
    for (auto &instruction:instructions(function))
      if (auto *compare=dyn_cast<ICmpInst>(&instruction))
        if (compare->getOperand(0)->getType()->isIntegerTy(32) &&
            isa<ConstantInt>(compare->getOperand(1))) compares.push_back(compare);
    for (auto *compare:compares) {
      auto *branch=dyn_cast<BranchInst>(compare->getParent()->getTerminator());
      if (!branch || !branch->isConditional() || branch->getCondition()!=compare) continue;
      auto *guarded=compare->getOperand(0);
      auto *truncate=dyn_cast<TruncInst>(origin(guarded,true));
      if (!truncate || !truncate->getSrcTy()->isIntegerTy(64)) continue;
      auto *word=truncate->getOperand(0);
      for (auto *edge:branch->successors()) {
        if (edge->getSinglePredecessor()!=branch->getParent() ||
            !dominators.isReachableFromEntry(branch->getParent())) continue;
        SmallVector<Use *,16> uses;
        for (auto &instruction:instructions(function)) {
          if (!dominators.dominates(edge,instruction.getParent())) continue;
          if (auto *view=dyn_cast<TruncInst>(&instruction)) {
            if (view->getDestTy()->isIntegerTy(32) &&
                same_scalar_diamond(view->getOperand(0),word)) uses.push_back(&view->getOperandUse(0));
          } else if (auto *view=dyn_cast<BinaryOperator>(&instruction)) {
            if (view->getOpcode()!=Instruction::And || !view->getType()->isIntegerTy(64)) continue;
            auto *mask=dyn_cast<ConstantInt>(view->getOperand(1));
            if (mask && mask->getValue().getActiveBits()<=32 &&
                same_scalar_diamond(view->getOperand(0),word)) uses.push_back(&view->getOperandUse(0));
          }
        }
        if (uses.empty()) continue;
        IRBuilder<> builder(&*edge->getFirstInsertionPt());
        auto *wide=builder.CreateZExt(guarded,word->getType(),"guarded_low_word");
        for (auto *use:uses) use->set(wide);
        ++count;
      }
    }
  }
  return count;
}
// A loop re-entry reloads a scalar from the map and tests a 32-bit
// zero-extended copy of it against the iteration bound, while the merge PHI
// carries the unprojected 64-bit value into the scaled access. The verifier
// narrows the register the guard compares, never the one the scaling uses,
// so the offset is unbounded on the re-entry path (OTel request 11, insn 301
// after the reload at insn 315: "R1 unbounded memory access" at insn 301).
// Carry the projection onto the arm itself: the arm is then exactly the
// guarded value, and the widening stays on the narrowed register. Every real
// use of such a PHI reads only its low 32 bits, so the carried value is
// unchanged for every consumer.
static bool low_word_mask(BinaryOperator *operation) {
  if (operation->getOpcode()!=Instruction::And) return false;
  for (unsigned side=0;side<2;++side) {
    auto *mask=dyn_cast<ConstantInt>(operation->getOperand(side));
    if (mask && mask->getZExtValue()==0xffffffffu) return true;
  }
  return false;
}
// Exact lane projections retain the checker's existing scalar facts:
// ALU32 moves preserve word identities; narrow ANDs retain upper bounds.
static unsigned carry_low_word_comparisons(Module &module) {
  // Filling a mask's low zero bits leaves an unsigned comparison unchanged
  // at an aligned boundary. Keep the lane itself on the guard, so a copy
  // used after the branch carries the same scalar identity and range.
  SmallVector<ICmpInst *,16> comparisons;
  for (auto &function:module) for (auto &instruction:instructions(function))
    if (auto *compare=dyn_cast<ICmpInst>(&instruction))
      if (compare->isUnsigned()) comparisons.push_back(compare);
  for (auto *compare:comparisons) {
    auto *masked=dyn_cast<BinaryOperator>(compare->getOperand(0));
    auto *limit=dyn_cast<ConstantInt>(compare->getOperand(1));
    if (!masked || masked->getOpcode()!=Instruction::And || !limit) continue;
    unsigned side=isa<ConstantInt>(masked->getOperand(0))?0:1;
    auto *mask=dyn_cast<ConstantInt>(masked->getOperand(side));
    if (!mask || mask->isZero()) continue;
    auto low=APInt::getLowBitsSet(mask->getBitWidth(),
        mask->getValue().countr_zero());
    auto boundary=limit->getValue();
    if (compare->getPredicate()==ICmpInst::ICMP_UGT ||
        compare->getPredicate()==ICmpInst::ICMP_ULE) {
      if (boundary.isAllOnes()) continue;
      ++boundary;
    }
    if (low.isZero() || !(boundary & low).isZero()) continue;
    IRBuilder<> builder(compare);
    builder.SetCurrentDebugLocation(compare->getDebugLoc());
    auto *lane=builder.CreateAnd(masked->getOperand(1-side),
        ConstantInt::get(mask->getType(),mask->getValue() | low),"guard_lane");
    compare->setOperand(0,lane);
  }
  SmallVector<BinaryOperator *,16> projections;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *operation=dyn_cast<BinaryOperator>(&instruction);
    if (!operation || operation->getOpcode()!=Instruction::And ||
        !operation->getType()->isIntegerTy(64)) continue;
    auto *mask=dyn_cast<ConstantInt>(operation->getOperand(1));
    if (!mask) mask=dyn_cast<ConstantInt>(operation->getOperand(0));
    if (!mask) continue;
    auto bits=mask->getZExtValue();
    if (bits==255 || bits==65535 ||
        (bits==0xffffffffu && llvm::any_of(operation->users(),
            [](User *user) { return isa<ICmpInst>(user); })))
      projections.push_back(operation);
  }
  for (auto *projection:projections) {
    unsigned side=isa<ConstantInt>(projection->getOperand(0))?0:1;
    auto *mask=cast<ConstantInt>(projection->getOperand(side));
    auto *input=projection->getOperand(1-side);
    IRBuilder<> builder(projection);builder.SetCurrentDebugLocation(projection->getDebugLoc());
    Value *value;
    if (mask->getZExtValue()==0xffffffffu) {
      auto *word=builder.getInt32Ty();
      auto *signature=FunctionType::get(word,{word},false);
      auto *move=InlineAsm::get(signature,"$0 = $0","=w,0",true);
      value=builder.CreateZExt(builder.CreateCall(move,{builder.CreateTrunc(input,word)},
          "guard_word"),projection->getType());
    } else {
      auto *wide=projection->getType();
      auto *signature=FunctionType::get(wide,{wide,wide},false);
      auto *masking=InlineAsm::get(signature,"$0 &= $2","=r,0,i",true);
      value=builder.CreateCall(masking,{input,mask},"lane_bits");
    }
    projection->replaceAllUsesWith(value);projection->eraseFromParent();
  }
  return projections.size();
}
// A pointer-typed register PHI can carry only zero-extended scalar words.
// Follow its PHI cycle to every external definition; actual pointer inputs
// fail this test. Projecting these values to their low word is an identity.
static bool scalar_word_pointer(Value *value,SmallPtrSetImpl<Value *> &seen) {
  if (!seen.insert(value).second) return true;
  if (auto *phi=dyn_cast<PHINode>(value)) {
    for (auto &incoming:phi->incoming_values())
      if (!scalar_word_pointer(incoming,seen)) return false;
    return true;
  }
  auto *pointer=dyn_cast<IntToPtrInst>(value);
  if (!pointer || !pointer->getOperand(0)->getType()->isIntegerTy(64)) return false;
  auto *wide=dyn_cast<ZExtInst>(pointer->getOperand(0));
  return wide && wide->getSrcTy()->isIntegerTy(32);
}
static unsigned carry_guard_projections(Module &module) {
  unsigned count=0;
  for (auto &function:module) for (auto &block:function) for (auto &phi:block.phis()) {
    auto *type=dyn_cast<IntegerType>(phi.getType());
    bool scalar_pointer=phi.getType()->isPointerTy();
    SmallPtrSet<Value *,8> seen;
    if (scalar_pointer ? !scalar_word_pointer(&phi,seen) :
        (!type || type->getBitWidth()<=32)) continue;
    bool narrow=true;
    if (!scalar_pointer) for (auto &use:phi.uses()) {
      auto *instruction=dyn_cast<Instruction>(use.getUser());
      if (!instruction) { narrow=false;break; }
      if (isa<DbgInfoIntrinsic>(instruction)) continue;
      bool low=false;
      if (auto *truncate=dyn_cast<TruncInst>(instruction))
        low=truncate->getDestTy()->isIntegerTy(32);
      else if (auto *operation=dyn_cast<BinaryOperator>(instruction))
        low=low_word_mask(operation);
      if (!low) { narrow=false;break; }
    }
    if (!narrow) continue;
    for (unsigned index=0;index<phi.getNumIncomingValues();++index) {
      Value *arm=phi.getIncomingValue(index);
      auto matches_arm=[&](Value *value) {
        if (value==arm) return true;
        auto *bits=dyn_cast<PtrToIntInst>(value);
        return scalar_pointer && bits && bits->getOperand(0)==arm;
      };
      auto *incoming=phi.getIncomingBlock(index);
      auto *branch=dyn_cast<BranchInst>(incoming->getTerminator());
      if (!branch || !branch->isConditional() ||
          (branch->getSuccessor(0)!=&block && branch->getSuccessor(1)!=&block)) continue;
      auto *compare=dyn_cast<ICmpInst>(branch->getCondition());
      if (!compare) continue;
      Value *guarded=nullptr;
      for (unsigned side=0;side<2 && !guarded;++side) {
        if (!isa<ConstantInt>(compare->getOperand(1-side))) continue;
        auto *operand=compare->getOperand(side);
        if (auto *operation=dyn_cast<BinaryOperator>(origin(operand))) {
          if (!low_word_mask(operation)) continue;
          for (unsigned field_index=0;field_index<2;++field_index)
            if (matches_arm(operation->getOperand(field_index))) guarded=operand;
        } else if (auto *truncate=dyn_cast<TruncInst>(origin(operand))) {
          if (matches_arm(truncate->getOperand(0))) guarded=operand;
        }
      }
      // A pointer round trip adds no operation to the guarded 64-bit word.
      // Integer PHIs keep the same width as the compared register.
      if (!guarded || guarded==arm) continue;
      if (scalar_pointer) {
        if (!guarded->getType()->isIntegerTy(64)) continue;
        IRBuilder<> builder(incoming->getTerminator());
        guarded=builder.CreateIntToPtr(guarded,phi.getType(),"guarded_word");
      } else if (guarded->getType()!=phi.getType()) continue;
      phi.setIncomingValue(index,guarded);++count;
    }
  }
  return count;
}
// At a known interval boundary, equality is an ordered scalar predicate:
// x>=K makes x==K equivalent to x<=K. Its false edge then carries x>K,
// allowing the existing packet-bound lowering to describe both outcomes.
static ICmpInst::Predicate ordered_boundary(ICmpInst *compare,DominatorTree &tree) {
  auto predicate=compare->getPredicate();
  auto *node=tree.getNode(compare->getParent());
  if (!compare->isEquality() || !node) return predicate;
  auto *constant=cast<ConstantInt>(compare->getOperand(1));
  for (node=node->getIDom();node;node=node->getIDom()) {
    auto *branch=dyn_cast<BranchInst>(node->getBlock()->getTerminator());
    if (!branch || !branch->isConditional() ||
        branch->getSuccessor(0)==branch->getSuccessor(1)) continue;
    auto *guard=dyn_cast<ICmpInst>(branch->getCondition());
    if (!guard || guard->getOperand(0)->getType()!=compare->getOperand(0)->getType() ||
        origin(guard->getOperand(0))!=origin(compare->getOperand(0))) continue;
    auto *bound=dyn_cast<ConstantInt>(guard->getOperand(1));
    if (!bound) continue;
    for (unsigned edge=0;edge<2;++edge) {
      if (!tree.dominates(BasicBlockEdge(node->getBlock(),branch->getSuccessor(edge)),
                          compare->getParent())) continue;
      auto relation=edge?guard->getInversePredicate():guard->getPredicate();
      auto range=ConstantRange::makeExactICmpRegion(relation,bound->getValue());
      auto point=ConstantRange(constant->getValue());
      bool equal=predicate==ICmpInst::ICMP_EQ;
      if (range.icmp(ICmpInst::ICMP_UGE,point))
        return equal?ICmpInst::ICMP_ULE:ICmpInst::ICMP_UGT;
      if (range.icmp(ICmpInst::ICMP_ULE,point))
        return equal?ICmpInst::ICMP_UGE:ICmpInst::ICMP_ULT;
    }
  }
  return predicate;
}
// Memory access typing uses the provenance exposed by scalar normalization.
// Keep these shared implementations together; both ISA frontends call this stage.
namespace memory_access_typing {
// Clang can leave an asm-named extern's debug declaration detached from its
// actual LLVM global. BTF then omits the VAR and libbpf cannot open B. Rendered
// map bindings are zero-length byte arrays; describe that exact IR declaration
// under its linker name, without guessing which orphan C alias belongs to it.
static unsigned restore_map_extern_debug_info(Module &module) {
  auto *units=module.getNamedMetadata("llvm.dbg.cu");
  if (!units || !units->getNumOperands()) return 0;
  auto *unit=cast<DICompileUnit>(units->getOperand(0));
  DIBuilder builder(module,true,unit);
  unsigned count=0;
  for (auto &global:module.globals()) {
    auto *array=dyn_cast<ArrayType>(global.getValueType());
    if (!global.isDeclaration() || global.getSection()!=".ksyms" ||
        global.getMetadata(LLVMContext::MD_dbg) || !array ||
        array->getNumElements()!=0 || !array->getElementType()->isIntegerTy(8)) continue;
    auto *byte=builder.createBasicType("unsigned char",8,dwarf::DW_ATE_unsigned_char);
    auto *type=builder.createArrayType(0,8,byte,
        builder.getOrCreateArray({builder.getOrCreateSubrange(0,int64_t{0})}));
    global.addDebugInfo(builder.createGlobalVariableExpression(unit,global.getName(),
        global.getName(),unit->getFile(),0,type,false,false));
    ++count;
  }
  builder.finalize();
  return count;
}
// Empty memory-only templates are compiler barriers, with no architectural
// operation. Real helper/memory asm keeps its clobbers and ordering effects.
static unsigned remove_empty_memory_barriers(Module &module) {
  SmallVector<CallInst *,16> barriers;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *call=dyn_cast<CallInst>(&instruction);
    if (!call || !call->getType()->isVoidTy() || call->arg_size()!=0) continue;
    auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
    if (assembly && assembly->getAsmString().empty() &&
        assembly->getConstraintString()=="~{memory}" &&
        !assembly->isAlignStack() && !assembly->canThrow()) barriers.push_back(call);
  }
  for (auto *barrier:barriers) barrier->eraseFromParent();
  return barriers.size();
}
// The kernel lookup reads its key without retaining it; probe reads copy from
// source to destination (including zeroing destination on error). Keep map
// mutation and kernel-internal effects, and never promise disjoint arguments.
static unsigned describe_helper_memory(Module &module) {
  unsigned count=0;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *call=dyn_cast<CallInst>(&instruction);
    if (!call) continue;
    auto *target=dyn_cast<ConstantExpr>(call->getCalledOperand());
    if (!target || target->getOpcode()!=Instruction::IntToPtr) continue;
    auto *number=dyn_cast<ConstantInt>(target->getOperand(0));
    if (!number || number->getValue().getActiveBits()>32) continue;
    unsigned id=number->getZExtValue();
    if (id==BPF_FUNC_map_lookup_elem && call->arg_size()==2 &&
        call->getArgOperand(0)->getType()->isPointerTy() &&
        call->getArgOperand(1)->getType()->isPointerTy()) {
      call->setMemoryEffects(MemoryEffects::inaccessibleOrArgMemOnly());
      call->addParamAttr(1,Attribute::ReadOnly);
      call->addParamAttr(1,Attribute::NoCapture);
      ++count;
    } else if ((id==BPF_FUNC_probe_read || id==BPF_FUNC_probe_read_str ||
                id==BPF_FUNC_probe_read_user || id==BPF_FUNC_probe_read_kernel ||
                id==BPF_FUNC_probe_read_user_str || id==BPF_FUNC_probe_read_kernel_str) &&
               call->arg_size()==3 && call->getArgOperand(0)->getType()->isPointerTy() &&
               call->getArgOperand(2)->getType()->isPointerTy()) {
      // A probe-read length is u32 in a 64-bit BPF argument register.
      // Widen its call operand explicitly so upper register bits are zero.
      if (call->getArgOperand(1)->getType()->isIntegerTy(32)) {
        IRBuilder<> builder(call);
        auto *length=builder.CreateZExt(call->getArgOperand(1),builder.getInt64Ty());
        SmallVector<Type *,3> arguments;
        for (auto &argument:call->args()) arguments.push_back(argument->getType());
        arguments[1]=length->getType();
        call->mutateFunctionType(FunctionType::get(call->getType(),arguments,false));
        call->setArgOperand(1,length);
      }
      call->setMemoryEffects(MemoryEffects::inaccessibleOrArgMemOnly());
      call->addParamAttr(0,Attribute::WriteOnly);
      call->addParamAttr(0,Attribute::NoCapture);
      call->addParamAttr(2,Attribute::ReadOnly);
      call->addParamAttr(2,Attribute::NoCapture);
      ++count;
    }
  }
  return count;
}
// An unchanged Linux map lookup is null or a negative kernel address.
// LLVM may retain its sign comparison as an integer or fold ptrtoint into
// a pointer comparison. Both spellings express the same null predicate.
static unsigned canonical_map_lookup_sign_tests(Module &module) {
  unsigned count=0;
  for (auto &function:module) for (auto &instruction:instructions(function)) {
    auto *compare=dyn_cast<ICmpInst>(&instruction);
    if (!compare) continue;
    bool pointer=compare->getOperand(0)->getType()->isPointerTy();
    if (!pointer && !compare->getOperand(0)->getType()->isIntegerTy(64)) continue;
    Value *value=compare->getOperand(0);
    auto *boundary=dyn_cast<Constant>(compare->getOperand(1));
    auto predicate=compare->getPredicate();
    if (!boundary) {
      boundary=dyn_cast<Constant>(value);
      value=compare->getOperand(1);predicate=compare->getSwappedPredicate();
    }
    if (!boundary) continue;
    auto *integer=dyn_cast<ConstantInt>(pointer ?
        ConstantExpr::getPtrToInt(boundary,Type::getInt64Ty(module.getContext())) : boundary);
    if (!integer) continue;
    bool negative=(predicate==ICmpInst::ICMP_SLT && integer->isZero()) ||
                  (predicate==ICmpInst::ICMP_SLE && integer->isMinusOne());
    bool nonnegative=(predicate==ICmpInst::ICMP_SGE && integer->isZero()) ||
                     (predicate==ICmpInst::ICMP_SGT && integer->isMinusOne());
    if (!negative && !nonnegative) continue;
    auto *bits=dyn_cast<PtrToIntInst>(value);
    auto *lookup=dyn_cast_or_null<CallInst>(pointer?value:bits?bits->getPointerOperand():nullptr);
    if (!lookup || lookup->arg_size()!=2) continue;
    auto *target=dyn_cast<ConstantExpr>(lookup->getCalledOperand());
    if (!target || target->getOpcode()!=Instruction::IntToPtr) continue;
    auto *number=dyn_cast<ConstantInt>(target->getOperand(0));
    if (!number || number->getValue()!=BPF_FUNC_map_lookup_elem) continue;
    compare->setPredicate(negative?ICmpInst::ICMP_NE:ICmpInst::ICMP_EQ);
    compare->setOperand(0,lookup);
    compare->setOperand(1,ConstantPointerNull::get(cast<PointerType>(lookup->getType())));
    ++count;
  }
  return count;
}
// The frozen TC converter maps public tc_classid/u32 and queue_mapping/u32
// to physical sk_buff fields (qdisc_skb_cb.tc_classid at cb40+6, and
// sk_buff.queue_mapping, u16 at 124) with u16 stores. Use those public
// accessors for B; P's original physical stores are untouched.
static unsigned canonical_tc_class_stores(Module &module) {
  unsigned count=0;
  for (auto &function:module) {
    if (function.isDeclaration() || function.arg_empty() ||
        !function.getArg(0)->getType()->isPointerTy()) continue;
    auto section=function.getSection();
    if (section!="classifier" && section!="tc" && !section.starts_with("tc/")) continue;
    SmallVector<std::pair<CallInst *,int64_t>,4> stores;
    for (auto &instruction:instructions(function)) {
      auto *call=dyn_cast<CallInst>(&instruction);
      if (!call || !call->getType()->isVoidTy() || call->arg_size()!=2 ||
          !call->getArgOperand(0)->getType()->isPointerTy() ||
          !call->getArgOperand(1)->getType()->isIntegerTy(64)) continue;
      auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
      if (!assembly || assembly->getAsmString()!="*(u16 *)($0 + 0) = $1" ||
          assembly->getConstraintString()!="r,r,~{memory}" ||
          !assembly->hasSideEffects() || assembly->isAlignStack() || assembly->canThrow()) continue;
      int64_t offset=0;
      auto *base=origin(GetPointerBaseWithConstantOffset(origin(call->getArgOperand(0)),
          offset,module.getDataLayout()));
      auto *cast=dyn_cast<CallInst>(base);
      if (!cast || !kernel_context_cast(cast) ||
          origin(cast->getArgOperand(0))!=function.getArg(0)) continue;
      if (offset==46) stores.push_back({call,offsetof(__sk_buff,tc_classid)});
      else if (offset==124) stores.push_back({call,offsetof(__sk_buff,queue_mapping)});
    }
    for (auto [store,public_offset]:stores) {
      auto *signature=FunctionType::get(store->getType(),
          {function.getArg(0)->getType(),store->getArgOperand(1)->getType()},false);
      auto *operation=InlineAsm::get(signature,"*(u32 *)($0 + "+
          std::to_string(public_offset)+") = $1","r,r,~{memory}",true);
      IRBuilder<> builder(store);builder.SetCurrentDebugLocation(store->getDebugLoc());
      builder.CreateCall(operation,{function.getArg(0),store->getArgOperand(1)});
      store->eraseFromParent();++count;
    }
  }
  return count;
}
static Value *context_origin(Value *value) {
  while (auto *call=dyn_cast<CallInst>(value)) {
    auto *assembly=dyn_cast<InlineAsm>(call->getCalledOperand());
    if (!assembly || !tied_identity(call,assembly)) break;
    value=call->getArgOperand(0);
  }
  return value;
}
// A tag-one guard identifies the context member of the simulator's paired
// pointer/tag PHIs. Resolve only matching incoming edges; every remaining
// edge must denote the same displacement from the original context.
static bool context_tag_edge_possible(BasicBlock *block,Value *tag) {
  SmallPtrSet<BasicBlock *,8> visited;
  while (visited.insert(block).second) {
    auto *previous=block->getSinglePredecessor();
    if (!previous) break;
    auto *branch=dyn_cast<BranchInst>(previous->getTerminator());
    auto *compare=branch && branch->isConditional()?
        dyn_cast<ICmpInst>(branch->getCondition()):nullptr;
    if (compare && branch->getSuccessor(0)!=branch->getSuccessor(1)) {
      for (unsigned i=0;i<2;++i) {
        auto *constant=dyn_cast<ConstantInt>(compare->getOperand(i));
        if (!constant || context_origin(compare->getOperand(1-i))!=tag) continue;
        auto predicate=compare->getPredicate();
        if (predicate!=ICmpInst::ICMP_EQ && predicate!=ICmpInst::ICMP_NE) continue;
        bool condition=constant->equalsInt(1)==(predicate==ICmpInst::ICMP_EQ);
        if (branch->getSuccessor(condition?0:1)!=block) return false;
      }
    }
    block=previous;
  }
  return true;
}
static bool tagged_context_offset(Value *value,Value *tag,Value *context,
    const DataLayout &layout,SmallPtrSetImpl<Value *> &active,int64_t &offset) {
  value=context_origin(value);tag=context_origin(tag);
  if (auto *constant=dyn_cast<ConstantInt>(tag))
    if (!constant->equalsInt(1)) return false;
  if (value==context) {offset=0;return true;}
  if (!active.insert(value).second) return false;
  bool resolved=false;
  if (auto *phi=dyn_cast<PHINode>(value)) {
    auto *tags=dyn_cast<PHINode>(tag);
    // A later tag merge can add scalar alternatives without changing the
    // earlier pointer. Under tag==1, its sole surviving tag is also one.
    SmallPtrSet<Value *,8> tag_chain;
    while (tags && tags->getParent()!=phi->getParent() && tag_chain.insert(tags).second) {
      Value *surviving=nullptr;
      bool unique=true;
      for (auto &incoming:tags->incoming_values()) {
        auto *candidate=context_origin(incoming.get());
        if (auto *constant=dyn_cast<ConstantInt>(candidate))
          if (!constant->equalsInt(1)) continue;
        if (surviving && surviving!=candidate) {unique=false;break;}
        surviving=candidate;
      }
      if (!unique || !surviving || surviving==tag) break;
      tag=surviving;tags=dyn_cast<PHINode>(tag);
    }
    bool paired=tags && tags->getParent()==phi->getParent();
    bool any=false,valid=true;
    for (unsigned i=0;i<phi->getNumIncomingValues();++i) {
      if (!context_tag_edge_possible(phi->getIncomingBlock(i),tag)) continue;
      Value *incoming_tag=paired?tags->getIncomingValueForBlock(phi->getIncomingBlock(i)):tag;
      if (!incoming_tag) {valid=false;break;}
      if (auto *constant=dyn_cast<ConstantInt>(context_origin(incoming_tag)))
        if (!constant->equalsInt(1)) continue;
      int64_t incoming_offset=0;
      if (!tagged_context_offset(phi->getIncomingValue(i),incoming_tag,context,
          layout,active,incoming_offset) || (any && incoming_offset!=offset)) {
        valid=false;break;
      }
      offset=incoming_offset;any=true;
    }
    resolved=valid && any;
  } else if (auto *cast=dyn_cast<CastInst>(value)) {
    if (isa<IntToPtrInst>(cast) || isa<PtrToIntInst>(cast) || isa<BitCastInst>(cast))
      if (layout.getTypeSizeInBits(cast->getSrcTy())==layout.getTypeSizeInBits(cast->getDestTy()))
        resolved=tagged_context_offset(cast->getOperand(0),tag,context,layout,active,offset);
  } else if (auto *add=dyn_cast<BinaryOperator>(value)) {
    if (add->getOpcode()==Instruction::Add && add->getType()->isIntegerTy(64)) {
      for (unsigned i=0;i<2 && !resolved;++i)
        if (auto *constant=dyn_cast<ConstantInt>(context_origin(add->getOperand(i)))) {
          int64_t base=0;
          resolved=tagged_context_offset(add->getOperand(1-i),tag,context,layout,active,base) &&
              !__builtin_add_overflow(base,constant->getSExtValue(),&offset);
        }
    }
  } else if (value->getType()->isPointerTy()) {
    int64_t displacement=0,base_offset=0;
    auto *base=GetPointerBaseWithConstantOffset(value,displacement,layout);
    if (base!=value)
      resolved=tagged_context_offset(base,tag,context,layout,active,base_offset) &&
          !__builtin_add_overflow(base_offset,displacement,&offset);
  }
  active.erase(value);return resolved;
}
static Value *guarded_context_tag(BasicBlock *block) {
  auto *predecessor=block->getSinglePredecessor();
  auto *branch=predecessor?dyn_cast<BranchInst>(predecessor->getTerminator()):nullptr;
  if (!branch || !branch->isConditional() || branch->getSuccessor(0)==branch->getSuccessor(1)) return nullptr;
  auto *compare=dyn_cast<ICmpInst>(branch->getCondition());
  if (!compare) return nullptr;
  bool equal_edge=branch->getSuccessor(0)==block;
  if (compare->getPredicate()!=(equal_edge?ICmpInst::ICMP_EQ:ICmpInst::ICMP_NE)) return nullptr;
  for (unsigned i=0;i<2;++i)
    if (auto *constant=dyn_cast<ConstantInt>(compare->getOperand(i)))
      if (constant->getType()->isIntegerTy(8) && constant->equalsInt(1)) return compare->getOperand(1-i);
  return nullptr;
}
// Tracing contexts contain scalar register values. Keep the original context
// operand and put a proven constant displacement in the memory instruction.
// An opaque identity used by the simulator can otherwise make LLVM allocate
// ctx+K as a separate pointer, which the stock verifier treats differently.
static unsigned canonical_context_loads(Module &module) {
  unsigned count=0;
  for (auto &function:module) {
    if (function.isDeclaration() || function.arg_empty() ||
        !function.getArg(0)->getType()->isPointerTy()) continue;
    auto section=function.getSection();
    if (section!="kprobe" && !section.starts_with("kprobe/") &&
        section!="tracepoint" && !section.starts_with("tracepoint/")) continue;
    SmallVector<LoadInst *,16> loads;
    for (auto &instruction:instructions(function))
      if (auto *load=dyn_cast<LoadInst>(&instruction)) loads.push_back(load);
    // Distribute a first-in-block load over its existing incoming edges.
    // Split conditional edges so each path retains exactly its observation.
    SmallVector<LoadInst *,16> distributed;
    for (auto *load:loads) {
      auto *phi=dyn_cast<PHINode>(load->getPointerOperand());
      if (!phi || phi->getParent()!=load->getParent() || load->isAtomic() ||
          load->getParent()->getFirstNonPHIOrDbg()!=load) {
        distributed.push_back(load);continue;
      }
      bool safe=true,context_edge=false;
      for (unsigned i=0;i<phi->getNumIncomingValues();++i) {
        auto *block=phi->getIncomingBlock(i);
        auto *branch=dyn_cast<BranchInst>(block->getTerminator());
        if (!branch || (branch->isConditional() &&
            branch->getSuccessor(0)==branch->getSuccessor(1))) {safe=false;break;}
        auto *tag=guarded_context_tag(block);
        SmallPtrSet<Value *,32> active;int64_t offset=0;
        if (tag && tagged_context_offset(phi->getIncomingValue(i),tag,function.getArg(0),
            module.getDataLayout(),active,offset)) context_edge=true;
      }
      if (!safe || !context_edge) {distributed.push_back(load);continue;}
      for (unsigned i=0;i<phi->getNumIncomingValues();++i) {
        auto *block=phi->getIncomingBlock(i);
        if (block->getSingleSuccessor()!=load->getParent())
          SplitEdge(block,load->getParent());
      }
      auto *result=PHINode::Create(load->getType(),phi->getNumIncomingValues(),
          "edge_load",&*load->getParent()->begin());
      for (unsigned i=0;i<phi->getNumIncomingValues();++i) {
        auto *block=phi->getIncomingBlock(i);
        auto *copy=cast<LoadInst>(load->clone());
        copy->setOperand(0,phi->getIncomingValue(i));
        copy->insertBefore(block->getTerminator());
        result->addIncoming(copy,block);distributed.push_back(copy);
      }
      load->replaceAllUsesWith(result);load->eraseFromParent();
    }
    for (auto *load:distributed) {
      if (load->isAtomic() || !load->getType()->isIntegerTy()) continue;
      unsigned width=load->getType()->getIntegerBitWidth();
      if (width!=8 && width!=16 && width!=32 && width!=64) continue;
      int64_t offset=0;
      auto *base=GetPointerBaseWithConstantOffset(context_origin(load->getPointerOperand()),
          offset,module.getDataLayout());
      if (context_origin(base)!=function.getArg(0)) {
        SmallPtrSet<Value *,32> active;
        Value *tag=ConstantInt::get(Type::getInt8Ty(module.getContext()),1);
        if (!tagged_context_offset(load->getPointerOperand(),tag,function.getArg(0),
            module.getDataLayout(),active,offset)) {
          tag=guarded_context_tag(load->getParent());
          if (!tag || !tagged_context_offset(load->getPointerOperand(),tag,function.getArg(0),
              module.getDataLayout(),active,offset)) continue;
        }
      }
      if (offset < -32768 || offset > 32767) continue;
      std::string displacement=offset<0?" - "+std::to_string(-offset):" + "+std::to_string(offset);
      std::string assembly="$0 = *(u"+std::to_string(width)+" *)($1"+displacement+")";
      auto *wide=Type::getInt64Ty(module.getContext());
      auto *signature=FunctionType::get(wide,{function.getArg(0)->getType()},false);
      auto *operation=InlineAsm::get(signature,assembly,"=r,r,~{memory}",load->isVolatile());
      IRBuilder<> builder(load);builder.SetCurrentDebugLocation(load->getDebugLoc());
      Value *result=builder.CreateCall(operation,{function.getArg(0)},"ctx_load");
      if (width!=64) result=builder.CreateTrunc(result,load->getType());
      load->replaceAllUsesWith(result);load->eraseFromParent();++count;
    }
  }
  return count;
}
} // namespace memory_access_typing

// Preserve the established operation order: scalar normalization exposes
// memory provenance, and context normalization precedes packet range shaping.
static int shape_program(Module &program) {
  auto *module=&program;
  auto &context=program.getContext();
  unsigned externs=memory_access_typing::restore_map_extern_debug_info(*module);
  unsigned constants=fold_constant_identities(*module);
  unsigned finite_reads=split_finite_packet_reads(*module);
  unsigned live_identities=normalize_live_integer_identities(*module);
  unsigned memory_barriers=memory_access_typing::remove_empty_memory_barriers(*module);
  unsigned helper_memory=memory_access_typing::describe_helper_memory(*module);
  unsigned map_signs=memory_access_typing::canonical_map_lookup_sign_tests(*module);
  unsigned private_stack=normalize_private_stack_accesses(*module);
  unsigned unused=remove_unused_private_inputs(*module);
  unsigned contexts=memory_access_typing::canonical_context_loads(*module);
  unsigned debug_variables=remove_debug_variable_intrinsics(*module);
  unsigned equality_edges=fold_equality_edges(*module);
  unsigned lane_identities=carry_low_word_comparisons(*module);
  unsigned guard_projections=carry_guard_projections(*module);
  unsigned mask_equalities=carry_mask_equalities(*module);
  unsigned low_words=reuse_guarded_low_words(*module);
  unsigned class_stores=memory_access_typing::canonical_tc_class_stores(*module);
  unsigned packet_ends=canonical_skb_packet_ends(*module);
  unsigned count=0,stale_headlen=0;
  for (auto &function:*module) {
    if (function.isDeclaration() || function.arg_empty()) continue;
    auto section=function.getSection();int64_t data,end;
    if (section=="xdp" || section.starts_with("xdp/")) {
      data=offsetof(xdp_md,data);end=offsetof(xdp_md,data_end);
    } else if (section=="tc" || section=="classifier" || section.starts_with("tc/") || section.starts_with("cgroup_skb/")) {
      data=offsetof(__sk_buff,data);end=offsetof(__sk_buff,data_end);
    } else continue;
    SmallVector<ICmpInst *,8> comparisons;
    for (auto &instruction:instructions(function)) if (auto *compare=dyn_cast<ICmpInst>(&instruction)) comparisons.push_back(compare);
    // Consult original branch guards before their pointer-bound expansion.
    std::stable_partition(comparisons.begin(),comparisons.end(),
        [](ICmpInst *compare) { return compare->isEquality(); });
    DominatorTree dominators(function);
    for (auto *compare:comparisons) {
      auto *span=compare->getOperand(0);
      auto *threshold=compare->getOperand(1);
      auto compare_predicate=compare->getPredicate();
      // `threshold > span` is `span < threshold`: when only the second
      // operand is a packet span (a headlen or end-minus-data difference)
      // and the first is not, read the compare with its operands exchanged.
      // The same predicate on the same two values, so nothing is assumed.
      if (!compare->isEquality() && !isa<ConstantInt>(span)) {
        auto span_shaped=[&](Value *value) {
          Instruction *ignored_length=nullptr,*ignored_nonlinear=nullptr;
          if (data==offsetof(__sk_buff,data) &&
              skb_headlen_difference(value,function,&ignored_length,&ignored_nonlinear,true)) return true;
          auto *sub=dyn_cast<BinaryOperator>(origin(value));
          return sub && sub->getOpcode()==Instruction::Sub;
        };
        if (!span_shaped(span) && span_shaped(threshold)) {
          std::swap(span,threshold);compare_predicate=compare->getSwappedPredicate();
        }
      }
      auto *difference=dyn_cast<BinaryOperator>(origin(span));
      auto *constant=dyn_cast<ConstantInt>(threshold);
      if (!constant && !ICmpInst::isUnsigned(compare_predicate)) continue;
      // The one frozen kernel's sk_buff u32 len/data_len fields are112/116
      // (the target vmlinux.h layout is checked by the regression recipe).
      Instruction *length_read=nullptr,*nonlinear_read=nullptr;
      auto *headlen_difference=data==offsetof(__sk_buff,data)?
          skb_headlen_difference(span,function,&length_read,&nonlinear_read,
              ICmpInst::isUnsigned(compare_predicate)):nullptr;
      bool headlen=headlen_difference &&
          (threshold->getType()->isIntegerTy(32) || threshold->getType()->isIntegerTy(64));
      if (headlen) difference=headlen_difference;
      if (headlen && (!current_headlen(length_read,compare) || !current_headlen(nonlinear_read,compare))) {
        ++stale_headlen;continue;
      }
      if (!headlen && (!constant || !difference || difference->getOpcode()!=Instruction::Sub ||
          !constant->getType()->isIntegerTy(64) || !difference->getType()->isIntegerTy(64) ||
          !field(difference->getOperand(0),function,end) || !field(difference->getOperand(1),function,data))) continue;
      auto predicate=constant?ordered_boundary(compare,dominators):compare_predicate;
      auto size=constant?constant->getValue():
          computeKnownBits(threshold,module->getDataLayout()).getMaxValue();
      bool signed_compare=ICmpInst::isSigned(predicate);
      if (signed_compare && size.isNegative()) continue;
      bool inverse=predicate==ICmpInst::ICMP_SGE || predicate==ICmpInst::ICMP_UGE || predicate==ICmpInst::ICMP_SGT || predicate==ICmpInst::ICMP_UGT;
      bool inclusive=predicate==ICmpInst::ICMP_SLE || predicate==ICmpInst::ICMP_ULE || predicate==ICmpInst::ICMP_SGT || predicate==ICmpInst::ICMP_UGT;
      if (!inverse && !inclusive && predicate!=ICmpInst::ICMP_SLT && predicate!=ICmpInst::ICMP_ULT) continue;
      if (inclusive) { if (size.isMaxValue()) continue; ++size; }
      // A bounded unsigned register threshold carries the same lower-bound
      // fact as a constant. The stock verifier tracks direct packet ranges
      // below 64 KiB, so a threshold whose bits are unknown (a config word
      // read from a frozen map) enters the bound as threshold & 0xffff: the
      // masked extent never exceeds the threshold, so the fact stays implied
      // by the original predicate, and the verifier folds the mask on the
      // load-time constant.
      bool masked=!constant && size.ugt(65535);
      IRBuilder<> builder(compare);builder.SetCurrentDebugLocation(compare->getDebugLoc());
      auto *start=difference->getOperand(1),*finish=difference->getOperand(0);
      if (headlen) {
        auto *wide=Type::getInt64Ty(context);
        auto *signature=FunctionType::get(wide,{function.getArg(0)->getType(),wide},false);
        auto *operation=InlineAsm::get(signature,"$0 = *(u32 *)($1 + $2)","=r,r,i,~{memory}",true);
        start=builder.CreateCall(operation,{function.getArg(0),ConstantInt::get(wide,data)},"packet_data");
        finish=builder.CreateCall(operation,{function.getArg(0),ConstantInt::get(wide,end)},"packet_end");
      }
      Value *extent=constant?ConstantInt::get(context,size.zextOrTrunc(64)):
          builder.CreateZExtOrTrunc(threshold,builder.getInt64Ty());
      if (masked) extent=builder.CreateAnd(extent,builder.getInt64(65535),"packet_extent");
      if (!constant && inclusive) extent=builder.CreateAdd(extent,builder.getInt64(1));
      auto *bound=builder.CreateAdd(start,extent,"packet_bound");
      // The original scalar predicate retains wrap/overflow behavior. On an
      // ordered packet span <=PTRDIFF_MAX, accepting it already implies
      // start+K<=end. Express that same fact in the verifier's pointer form;
      // no numeric comparison of a packet pointer against ULONG_MAX is needed.
      auto *original=builder.CreateICmp(predicate,span,threshold);
      auto *original_reject=inverse?builder.CreateNot(original):original;
      auto *reject=builder.CreateOr(original_reject,builder.CreateICmpUGT(bound,finish));
      compare->replaceAllUsesWith(inverse?builder.CreateNot(reject):reject);
      compare->eraseFromParent();++count;
    }
  }
  unsigned packet_values=reuse_packet_data_values(*module);
  unsigned pointer_differences=anchor_pointer_differences(*module);
  unsigned high_masks=widen_high_mask_compares(*module);
  unsigned or_high_words=split_or_high_word_predicates(*module);
  unsigned stack_pointer_subtractions=eliminate_stack_pointer_subtractions(*module);
  if (verifyModule(*module,&errs())) return 1;
  std::error_code ec;ToolOutputFile output(Output,ec,sys::fs::OF_None);
  if (ec) { errs()<<ec.message()<<'\n';return 1; }
  WriteBitcodeToFile(*module,output.os());output.keep();output.os().flush();
  if (output.os().has_error()) { errs()<<"write packet bounds IR failed\n";return 1; }
  errs()<<"map lookup sign predicates canonicalized="<<map_signs<<"\n";
  errs()<<"native SKB packet endpoints canonicalized="<<packet_ends<<'\n';
  errs()<<"packet length predicates lowered="<<count<<'\n';
  errs()<<"head length predicates with intervening writes="<<stale_headlen<<'\n';
  errs()<<"finite packet reads split="<<finite_reads<<'\n';
  errs()<<"packet data reload values unified="<<packet_values<<'\n';
  errs()<<"TC class stores canonicalized="<<class_stores<<'\n';
  errs()<<"map extern debug declarations restored="<<externs<<'\n';
  errs()<<"unused private inputs removed="<<unused<<'\n';
  errs()<<"constant context loads canonicalized="<<contexts<<'\n';
  errs()<<"debug variable intrinsics removed="<<debug_variables<<'\n';
  errs()<<"equality-edge PHI expressions folded="<<equality_edges<<'\n';
  errs()<<"tied integer constant identities folded="<<constants<<'\n';
  errs()<<"low-word comparison identities="<<lane_identities<<char(10);
  errs()<<"guard projections carried onto PHI arms="<<guard_projections<<'\n';
  errs()<<"live integer identities normalized="<<live_identities<<'\n';
  errs()<<"empty memory barriers removed="<<memory_barriers<<'\n';
  errs()<<"helper memory contracts described="<<helper_memory<<'\n';
  errs()<<"private stack accesses normalized="<<private_stack<<'\n';
  errs()<<"stack pointer subtractions eliminated="<<stack_pointer_subtractions<<'\n';
  errs()<<"pointer differences anchored="<<pointer_differences<<'\n';
  errs()<<"high-mask compares widened="<<high_masks<<'\n';
  errs()<<"OR high-word predicates split="<<or_high_words<<'\n';
  return 0;
}
} // namespace verifier_shaping

int main(int argc,char **argv) {
  cl::ParseCommandLineOptions(argc,argv);
  LLVMContext context;SMDiagnostic error;auto module=parseIRFile(Input,error,context);
  if (!module) { error.print(argv[0],errs());return 1; }
  return verifier_shaping::shape_program(*module);
}
