from pathlib import Path
import sys, json, re, hashlib, shutil, os
from datetime import datetime
import numpy as np
import pandas as pd
S = Path(os.environ['SMF_CORE_OUTPUT'])
B = Path(os.environ['SMF_DRILL_ROOT'])
O = Path(os.environ['SMF_SUPPLEMENT_OUTPUT'])
I = O / '06_reproducibility/internal'
POS = ['CB','FB','DM/CM','AM','WM','CF']
SEED = 20261102
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
for folder in ['01_manuscript','02_figures_tables','03_supplementary/Supplementary_Figures','04_references','05_review_reports','06_reproducibility/internal','06_reproducibility/code']:
    (O/folder).mkdir(parents=True, exist_ok=True)
def clean(v):
    if isinstance(v, dict): return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v, (list,tuple)): return [clean(x) for x in v]
    if isinstance(v, np.integer): return int(v)
    if isinstance(v, np.bool_): return bool(v)
    if isinstance(v, (float,np.floating)) and not np.isfinite(v): return None
    if isinstance(v, (datetime,Path)): return str(v)
    return v
def dump(p,v):
    p=O/p; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(clean(v),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def write(p,s):
    p=O/p; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding='utf-8')
def save(p,d):
    p=O/p; p.parent.mkdir(parents=True,exist_ok=True); d.to_csv(p,index=False,encoding='utf-8-sig')
def read(p): return pd.read_csv(S/p,low_memory=False)
def frozen(n): return pd.read_csv(Path(os.environ['SMF_FROZEN_INPUT'])/(n+'.csv'),low_memory=False)
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''): h.update(block)
    return h.hexdigest()
def mdtable(d):
    def cell(v):
        if pd.isna(v): return '—'
        if isinstance(v,(float,np.floating)): return f'{v:.4f}'
        return str(v).replace('|','／').replace('\n',' ')
    return '| '+' | '.join(map(str,d.columns))+' |\n|'+'|'.join(['---']*len(d.columns))+'|\n'+'\n'.join('| '+' | '.join(cell(x) for x in row)+' |' for row in d.values.tolist())
