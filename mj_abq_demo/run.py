from pathlib import Path
import tempfile, subprocess, sys
root=Path(__file__).resolve().parent
work=Path(tempfile.mkdtemp(prefix='mj_abq_'))
print('Work folder',work,flush=True)
for args in [['coupled.py','ref'],['coupled.py'],['compare.py',str(work),str(work/'report')]]:
    subprocess.run([sys.executable,'-B',str(root/args[0]),*args[1:]],cwd=work,check=True)
print(work/'report')
