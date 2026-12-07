from stage35_common import *
from scipy import stats
from statsmodels.stats.multitest import multipletests
import statsmodels.api as sm
import warnings
d=data('analysis_records');tr=read('01_unified_data/Inseason_Whole_Sessions.csv');metrics=['duration_minutes','td','hsr','sprint','pl','td_per_min','hsr_per_min','sprint_per_min','pl_per_min','vmax','mii1_distance_rate','mii3_distance_rate','mii5_distance_rate','mii1_pl_rate','mii3_pl_rate','mii5_pl_rate'];records=[]
for md,g in tr.groupby('md_label'):
 for k in metrics:
  z=g[g[k].notna()];ev=z.groupby('event_id')[k].mean();records.append(dict(md_label=md,metric=k,N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),C=z.interval_id.nunique(),event_equal_mean=ev.mean(),event_SD=ev.std(),record_mean=z[k].mean(),record_SD=z[k].std(),median=z[k].median(),q25=z[k].quantile(.25),q75=z[k].quantile(.75),minimum=z[k].min(),maximum=z[k].max()))
md=pd.DataFrame(records);save('02_whole_session_analysis/All_MD_Whole_Session_Results.csv',md)
cohorts=[('A_all',tr),('A_in_B_events',tr[tr.event_id.isin(tr.loc[tr.strict_drill_session,'event_id'])]),('B_strict_drills',tr[tr.strict_drill_session]),('A_without_B',tr[~tr.strict_drill_session])];cmp=[]
for scope,g in cohorts:
 for day,gg in [('all_MD',g),*list(g.groupby('md_label'))]:
  for k in metrics:
   z=gg[gg[k].notna()];cmp.append(dict(cohort=scope,md_label=day,metric=k,N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),C=z.interval_id.nunique(),event_equal_mean=z.groupby('event_id')[k].mean().mean(),median=z[k].median()))
save('02_whole_session_analysis/A_B_Whole_Session_Comparison.csv',pd.DataFrame(cmp))
# Historical model design and source populations are reproduced, not replaced with a new MD model.
old=data('md_model_contrasts');old_diag=data('md_model_diagnostics');fitrows=[];diags=[];resids=[];checks=[]
for metric in ['td_per_min','hsr_per_min','mii3_distance_rate']:
 z=tr[tr.md_label.isin([f'MD-{n}' for n in range(1,6)])][['record_id','player_id','event_date','month','position_code','md_label',metric]].dropna().copy();z['y']=np.log1p(z[metric]) if metric=='hsr_per_min' else z[metric];z['all_group']=1
 with warnings.catch_warnings(record=True) as ww:
  warnings.simplefilter('always');model=sm.MixedLM.from_formula("y ~ C(md_label, Treatment(reference='MD-1')) + C(month) + C(position_code)",groups='all_group',re_formula='0',vc_formula={'player':'0+C(player_id)','date':'0+C(event_date)'},data=z,use_sparse=False);fit=model.fit(reml=True,method='lbfgs',maxiter=150,disp=False)
 ci=fit.conf_int();message=' | '.join(str(w.message) for w in ww);residual=np.asarray(fit.resid);pred=np.asarray(fit.fittedvalues)
 for term,beta in fit.fe_params.items():fitrows.append(dict(metric=metric,term=term,coefficient=beta,SE=fit.bse[term],Wald_CI_low=ci.loc[term,0],Wald_CI_high=ci.loc[term,1],P_raw=fit.pvalues[term],N=len(z),P=z.player_id.nunique(),dates=z.event_date.nunique()))
 for oo in old[old.metric.eq(metric)].itertuples():checks.append(dict(metric=metric,term=oo.term,old_coefficient=oo.coefficient,new_coefficient=fit.fe_params[oo.term],absolute_difference=abs(oo.coefficient-fit.fe_params[oo.term]),same_N=len(z)==oo.records))
 diags.append(dict(metric=metric,N=len(z),P=z.player_id.nunique(),dates=z.event_date.nunique(),converged=bool(fit.converged),warnings=message,variance_date=fit.vcomp[0],variance_player=fit.vcomp[1],variance_residual=fit.scale,residual_skew=stats.skew(residual),residual_excess_kurtosis=stats.kurtosis(residual),large_standardized_residuals=int((np.abs(residual/np.sqrt(fit.scale))>3).sum()),design_rank=np.linalg.matrix_rank(model.exog),design_columns=model.exog.shape[1]))
 resids += [dict(metric=metric,record_id=rid,fitted=ph,residual=er) for rid,ph,er in zip(z.record_id,pred,residual)]
 write(f'02_whole_session_analysis/Full_MD_Model_{metric}.txt',str(fit.summary())+'\n\nWarnings: '+message)
 print('HISTORICAL MODEL',metric,len(z),bool(fit.converged),flush=True)
checks=pd.DataFrame(checks);assert checks.same_N.all() and checks.absolute_difference.max()<1e-5,checks.to_string()
co=pd.DataFrame(fitrows);ismd=co.term.str.contains('md_label');co.loc[ismd,'P_BH_12_MD_contrasts']=multipletests(co.loc[ismd,'P_raw'],method='fdr_bh')[1];save('02_whole_session_analysis/Full_MD_Model_Coefficients.csv',co);save('02_whole_session_analysis/Full_MD_Model_Diagnostics.csv',pd.DataFrame(diags));save('02_whole_session_analysis/Full_MD_Model_Residuals.csv',pd.DataFrame(resids));save('02_whole_session_analysis/Historical_MD_Model_Consistency.csv',checks)
write('09_review_reports/Full_MD_Result_Consistency.md','# 全MD结果一致性\n\n历史整课、位置、三联及微周期记录均保留在冻结副本。全MD描述用全部126课，活动内球员均值后活动等权；主模型按原设定保留MD−1至−5、月份和位置固定效应及球员/日期交叉随机截距，HSR/min用log1p。MD−6、MD−8PLUS与MD同日训练另作背景，不混入原模型。\n\n三个模型均按相同数据重新拟合，12个MD系数最大差为'+str(checks.absolute_difference.max())+'，样本数完全一致；12项BH家族重算。残差厚尾与异方差仍存在，完整诊断和条件残差保留。原机械模型及相关敏感性完整保留补充，未因新检验删除。\n')
archive_code(__file__);print('Maximum coefficient difference',checks.absolute_difference.max());print(md[md.metric.isin(['td','td_per_min','mii3_distance_rate'])][['md_label','metric','N','E','event_equal_mean']].round(3).to_string(index=False))
