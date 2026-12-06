from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/arange106')
subprocess.run(['python3',str(R/'analyze.py')],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['python3',str(R/'map_report.py')],check=True,stdin=subprocess.DEVNULL)
(R/'analysis.done').write_text('complete\n')
