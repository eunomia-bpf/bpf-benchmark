import Lake
open System Lake
def main (args : List String) : IO Unit := do
  for name in args do
    IO.println s!"{name}\t{← computeFileHash name true}"
