from stage36_common import *
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from scipy import stats
import warnings
tr=read('01_unified_data/Inseason_Whole_Sessions.csv');co=[];diag=[]
for metric in ['mii1_distance_rate','mii5_distance_rate','mii1_pl_rate','mii3_pl_rate','mii5_pl_rate']:
    z=tr[tr.md_label.isin([f'MD-{i}' for i in range(1,6)])][['player_id','event_date','month','position_code','md_label',metric]].dropna().copy();z['y']=z[metric];z['all_group']=1
    with warnings.catch_warnings(record=True) as ww:
        warnings.simplefilter('always')
        model=sm.MixedLM.from_formula("y ~ C(md_label, Treatment(reference='MD-1')) + C(month) + C(position_code)",groups='all_group',re_formula='0',vc_formula={'player':'0+C(player_id)','date':'0+C(event_date)'},data=z,use_sparse=False)
        fit=model.fit(reml=True,method='lbfgs',maxiter=200,disp=False)
    ci=fit.conf_int();msg=' | '.join(str(w.message) for w in ww)
    for term,b in fit.fe_params.items():co.append(dict(metric=metric,term=term,coefficient=b,SE=fit.bse[term],Wald_CI_low=ci.loc[term,0],Wald_CI_high=ci.loc[term,1],P_raw=fit.pvalues[term],N=len(z),P=z.player_id.nunique(),dates=z.event_date.nunique(),origin='新增多窗口补充模型'))
    er=np.asarray(fit.resid)
    diag.append(dict(metric=metric,N=len(z),P=z.player_id.nunique(),dates=z.event_date.nunique(),converged=bool(fit.converged),warnings=msg,variance_date=fit.vcomp[0],variance_player=fit.vcomp[1],variance_residual=fit.scale,residual_skew=stats.skew(er),residual_excess_kurtosis=stats.kurtosis(er),origin='新增补充模型，原尺度REML'))
    write('06_reproducibility/internal/Model_'+metric+'.txt',str(fit.summary())+'\n'+msg)
    print('MODEL',metric,len(z),fit.converged,flush=True)
old=read('02_whole_session_analysis/Full_MD_Model_Coefficients.csv');old=old[old.metric.eq('mii3_distance_rate')].copy();old['origin']='继承第35版已复核3分钟模型';old=old.drop(columns=['P_BH_12_MD_contrasts'],errors='ignore')
cc=pd.concat([pd.DataFrame(co),old],ignore_index=True);mask=cc.term.str.contains('md_label');cc.loc[mask,'P_BH_24_window_MD_contrasts']=multipletests(cc.loc[mask,'P_raw'],method='fdr_bh')[1]
dd=pd.concat([pd.DataFrame(diag),read('02_whole_session_analysis/Full_MD_Model_Diagnostics.csv').query("metric=='mii3_distance_rate'")],ignore_index=True)
save('03_supplementary/tables/Peak_MD_Model_Coefficients.csv',cc);save('03_supplementary/tables/Peak_MD_Model_Diagnostics.csv',dd)
rec=pd.read_csv(I/'Peak_Paired_Records.csv');out=[]
for (fam,w),z in rec[rec.cohort.eq('window_specific')].groupby(['family','window']):
    if w==3:
        label='TD_peak3' if fam=='running' else 'PL_peak3';a=read('03_change_contrast/Crossed_REML_Diagnostics.csv');a=a[a.contrast.eq(label)].iloc[-1].to_dict();a.update(family=fam,window=w,origin='继承第35版');out.append(a);continue
    with warnings.catch_warnings(record=True) as ww:
        warnings.simplefilter('always');z=z.assign(all_group=1)
        mo=sm.MixedLM.from_formula('D ~ 1',groups='all_group',re_formula='0',vc_formula={'player':'0+C(player_id)','interval':'0+C(interval_id)'},data=z,use_sparse=False);fit=mo.fit(reml=True,method='lbfgs',maxiter=400,disp=False)
    b=float(fit.fe_params.iloc[0]);se=float(fit.bse_fe.iloc[0]);out.append(dict(family=fam,window=w,N=len(z),P=z.player_id.nunique(),C=z.interval_id.nunique(),estimate=b,SE=se,Wald_low=b-1.96*se,Wald_high=b+1.96*se,P_normal=2*stats.norm.sf(abs(b/se)),converged=bool(fit.converged),variance_interval=fit.vcomp[0],variance_player=fit.vcomp[1],variance_residual=fit.scale,warnings=' | '.join(str(x.message) for x in ww),origin='新增窗口敏感性'))
save('03_supplementary/tables/Peak_Window_Crossed_REML.csv',pd.DataFrame(out))
print('ALL PEAK MODELS COMPLETE',flush=True)
