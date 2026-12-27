"""Runs every script of the capsule in order and writes outputs/run_log.txt."""
import subprocess,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); log=[]
for s in ['refit_split.py','fig_split.py','fig_sens.py','fig_at2_ladder.py','fig_at3.py','fig_at4.py','fig_adev.py']:
    r=subprocess.run([sys.executable,os.path.join(HERE,s)],capture_output=True,text=True); log.append('== '+s+'\n'+r.stdout+r.stderr)
    if r.returncode: print('FAILED',s); print(r.stderr); sys.exit(1)
open(os.path.join(os.path.dirname(HERE),'outputs','run_log.txt'),'w').write('\n'.join(log)); print('\n'.join(log))
