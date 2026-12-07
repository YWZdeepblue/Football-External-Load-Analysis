from pathlib import Path
import os,sys,re,json,hashlib,shutil
from datetime import date,datetime,time,timedelta
import pandas as pd
import numpy as np
A=Path(os.environ['SMF_BASELINE_ROOT'])
B=Path(os.environ['SMF_DRILL_ROOT'])
O=Path(os.environ['SMF_CORE_OUTPUT'])
sys.stdout.reconfigure(encoding='utf8',errors='replace')
SEED=20261030;POS=['CB','FB','DM/CM','AM','WM','CF']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def clean(v):
 if isinstance(v,dict):return {str(k):clean(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [clean(x) for x in v]
 if isinstance(v,np.integer):return int(v)
 if isinstance(v,np.bool_):return bool(v)
 if isinstance(v,(float,np.floating)) and not np.isfinite(v):return None
 if isinstance(v,(date,datetime,time,timedelta,Path)):return str(v)
 return v
def dump(p,v):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(clean(v),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def write(p,v):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v,encoding='utf8')
def save(p,d):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True);d.to_csv(p,index=False,encoding='utf-8-sig')
def read(p):return pd.read_csv(O/p,low_memory=False)
def data(n):return pd.read_csv(Path(os.environ['SMF_FROZEN_INPUT'])/f'{n}.csv',low_memory=False)
def archive_code(p):
 (O/'10_reproducibility').mkdir(parents=True,exist_ok=True)
def mdtable(d):return '| '+' | '.join(map(str,d.columns))+' |\n|'+'|'.join(['---']*len(d.columns))+'|\n'+'\n'.join('| '+' | '.join('—' if pd.isna(v) else str(v).replace('\n','<br>').replace('|','／') for v in rr)+' |' for rr in d.values.tolist())
def fmt(v,n=2):return '—' if pd.isna(v) else f'{v:.{n}f}'
