"""Keep LLVM values at the two named generated source locations."""
from collections import Counter
from pathlib import Path
import json, re

ir = Path('/var/tmp/kprog-tmp/atetframe171/unoptimized.ll')
raw = Path('/workspaces/kprog-raw/atetframe171')
locations = {}
variables = {}
for line in ir.open():
    match = re.match(r'!(\d+) = .*DILocation\(line: (3611|4826),', line)
    if match:
        locations[match[1]] = int(match[2])
    variable = re.match(r'!(\d+) = !DILocalVariable\(name: "(__a64_(?:stack[^" ]*|sp))",', line)
    if variable:
        variables[variable[1]] = dict(name=variable[2], metadata=line.strip())
selected = {3611: [], 4826: []}
identifiers = set()
declarations = []
for line in ir.open():
    match = re.search(r'!dbg !(\d+)', line)
    if match and match[1] in locations:
        selected[locations[match[1]]].append(line.rstrip())
        identifiers.update(re.findall(r'%[-a-zA-Z$._0-9]+', line))
    declaration = re.search(r'@llvm.dbg.declare\(metadata ptr (%[-a-zA-Z$._0-9]+), metadata !(\d+),', line)
    if declaration and declaration[2] in variables:
        declarations.append(dict(variable=variables[declaration[2]], pointer=declaration[1],instruction=line.strip()))
        identifiers.add(declaration[1])
definitions = {}
allocas = []
for line in ir.open():
    match = re.match(r'  (%[-a-zA-Z$._0-9]+) = ', line)
    if match and match[1] in identifiers:
        definitions[match[1]] = line.strip()
    if ' = alloca ' in line and any(x in line for x in ['stack_tag', 'stack_width', 'stack_store', '__a64_sp']):
        allocas.append(line.strip())
report = dict(ir=str(ir), source_lines=selected, value_definitions=definitions,
              stack_allocas=allocas, stack_variable_declarations=declarations, debug_locations=locations)
(raw/'source-value-evidence.json').write_text(json.dumps(report, indent=2)+'\n')
for location, instructions in selected.items():
    print(json.dumps(dict(source_line=location,instructions=len(instructions),
                          operations=dict(Counter(re.sub(r'^.*? = ', '', line.strip()).split(' ',1)[0]
                                                  for line in instructions)))))
