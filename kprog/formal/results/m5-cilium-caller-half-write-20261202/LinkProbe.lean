import KProgFormal.Clight.Arm64Entry
import KProgFormal.Clight.Arm64Program
import CCLib.Linking
import Lean

example : (CC.Link.mergeComposites Arm64Program.composites Arm64Entry.composites).isSome = true := by decide +kernel
example : (CC.Link.mergeDefs Arm64Program.global_definitions Arm64Entry.global_definitions).isSome = true := by decide +kernel
