import os
from pathlib import Path
import subprocess,shutil,time
root=Path(__file__).resolve().parent
for mode in ['mpc','kinematic','distributing']:
 out=root/mode
 for i in range(45):
  if (out/'model.sta').exists() and 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in (out/'model.sta').read_text():break
  time.sleep(1)
 else:raise RuntimeError(mode+' incomplete')
 work=Path((out/'work.txt').read_text())
 shutil.copy(root/'extract.py',work)
 subprocess.run([os.environ.get("ABAQUS_COMMAND","abaqus"),'python','extract.py'],cwd=work,check=True)
 for f in ['history.csv','final_u.json']:shutil.copy(work/f,out/f)
 print(mode,'exported',flush=True)
