from stage35_common import *
(O/'10_reproducibility').mkdir(parents=True,exist_ok=True)
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
import warnings
pr=data('paired_records');di=data('analysis_records').set_index('record_id');ids=['player_id','interval_id','record_id_md3','record_id_md1'];strict=read('01_unified_data/Strict_Drill_Pair_Keys.csv');strict_ids=set(map(tuple,strict[ids].values))
def infer(z,column='D'):
 z=z.dropna(subset=[column]);y=z[column].to_numpy(float);nc=z.groupby('interval_id')[column].transform('count').to_numpy(float);w=1/nc;mu=np.sum(w*y)/w.sum();score=w*(y-mu);n=len(z);P=z.player_id.nunique();C=z.interval_id.nunique();K=1
 def component(group):
  g=pd.Series(score).groupby(pd.factorize(group)[0]).sum();G=len(g)
  return G/(G-1)*(n-1)/(n-K)*np.sum(g.to_numpy()**2)/(w.sum()**2) if G>1 else np.nan
 vp=component(z.player_id.to_numpy());vc=component(z.interval_id.to_numpy());vi=component((z.player_id+'|'+z.interval_id).to_numpy());var=vp+vc-vi;df=min(P,C)-1;se=np.sqrt(var) if np.isfinite(var) and var>0 else np.nan;crit=stats.t.ppf(.975,df) if df>0 else np.nan
 return dict(N=n,P=P,C=C,estimate=mu,SE=se,CI_low=mu-crit*se,CI_high=mu+crit*se,P_raw=2*stats.t.sf(abs(mu/se),df) if se>0 else np.nan,df=df,variance_player=vp,variance_interval=vc,variance_intersection=vi,variance_two_way=var)
sets=[('TD_peak3','td','mii3_distance_rate','primary'),('PL_peak3','pl','mii3_pl_rate','primary'),('TD_rate_peak3','td_per_min','mii3_distance_rate','secondary'),('PL_rate_peak3','pl_per_min','mii3_pl_rate','secondary')];records=[];summary=[];intervals=[];loo=[];lpo=[];models=[];sens=[];ixstore={}
rawbad=di[(di.raw_pl.notna()&di.pl.isna())].event_id.dropna().unique();dump('logs/PL_anomalous_activity_ids.json',list(rawbad))
for label,total,peak,role in sets:
 a=pr[pr.metric.eq(total)][ids+['md3','md1']].rename(columns={'md3':'total_md3','md1':'total_md1'});b=pr[pr.metric.eq(peak)][ids+['md3','md1']].rename(columns={'md3':'peak_md3','md1':'peak_md1'});z=a.merge(b,on=ids,validate='one_to_one');z=z[z.total_md3.gt(0)&z.peak_md3.gt(0)].copy();z['contrast']=label;z['total_metric']=total;z['peak_metric']=peak;z['total_change']=100*(z.total_md1/z.total_md3-1);z['peak_change']=100*(z.peak_md1/z.peak_md3-1);z['D']=z.peak_change-z.total_change;z['strict_drill_pair']=[tuple(x) in strict_ids for x in z[ids].values];z['event_id_md3']=z.record_id_md3.map(di.event_id);z['event_id_md1']=z.record_id_md1.map(di.event_id);z['duration_md3']=z.record_id_md3.map(di.duration_minutes);z['duration_md1']=z.record_id_md1.map(di.duration_minutes);z['duration_change']=100*(z.duration_md1/z.duration_md3-1)
 if total.startswith('td'):z['rate_change']=100*(z.record_id_md1.map(di.td_per_min)/z.record_id_md3.map(di.td_per_min)-1)
 else:z['rate_change']=100*(z.record_id_md1.map(di.pl_per_min)/z.record_id_md3.map(di.pl_per_min)-1)
 positive=z.total_md1.gt(0)&z.peak_md1.gt(0);z['log_D']=np.where(positive,100*(np.log(z.peak_md1/z.peak_md3)-np.log(z.total_md1/z.total_md3)),np.nan)
 eq=z.groupby('interval_id')[['total_md3','total_md1','peak_md3','peak_md1','total_change','peak_change','D','duration_change','rate_change']].mean();res=infer(z);res.update(contrast=label,total_metric=total,peak_metric=peak,role=role,**{c:float(eq[c].mean()) for c in eq if c!='D'},D=res['estimate'],ratio_of_means_total_change=100*(eq.total_md1.mean()/eq.total_md3.mean()-1),ratio_of_means_peak_change=100*(eq.peak_md1.mean()/eq.peak_md3.mean()-1))
 seed=SEED+int(hashlib.sha256(label.encode()).hexdigest()[:6],16);ix=np.random.default_rng(seed).integers(0,len(eq),(5000,len(eq)),dtype=np.int32);bs=eq.D.to_numpy()[ix].mean(axis=1);res['interval_bootstrap_low'],res['interval_bootstrap_high']=np.quantile(bs,[.025,.975]);ixstore[label]=ix;res['bootstrap_index_sha256']=hashlib.sha256(ix.tobytes()).hexdigest();summary.append(res);records.append(z)
 for cid,g in z.groupby('interval_id'):
  intervals.append(dict(contrast=label,interval_id=cid,N=len(g),P=g.player_id.nunique(),D=g.D.mean(),total_change=g.total_change.mean(),peak_change=g.peak_change.mean(),D_min=g.D.min(),D_max=g.D.max()))
 for cid in z.interval_id.unique():loo.append(dict(contrast=label,excluded_interval=cid,**infer(z[~z.interval_id.eq(cid)])))
 for pid in z.player_id.unique():lpo.append(dict(contrast=label,excluded_player=pid,**infer(z[~z.player_id.eq(pid)])))
 for scope,zz,col in [('positive_log_ratio',z[positive],'log_D'),('exclude_PL_anomalous_activities',z[~z.event_id_md3.isin(rawbad)&~z.event_id_md1.isin(rawbad)],'D'),('strict_drill_C',z[z.strict_drill_pair],'D')]:
  if len(zz):sens.append(dict(contrast=label,scope=scope,scale='100 log ratio difference' if col=='log_D' else 'percentage points',**infer(zz,col)))
 # Fixed primary diagnostic, with all warnings retained. No choice based on significance.
 for method in ['lbfgs','powell']:
  try:
   with warnings.catch_warnings(record=True) as ww:
    warnings.simplefilter('always');zz=z.assign(group_all=1);model=sm.MixedLM.from_formula('D ~ 1',groups='group_all',re_formula='0',vc_formula={'player':'0+C(player_id)','interval':'0+C(interval_id)'},data=zz,use_sparse=False);fit=model.fit(reml=True,method=method,maxiter=400,disp=False)
   est=float(fit.fe_params.iloc[0]);se=float(fit.bse_fe.iloc[0]);message=' | '.join(str(w.message) for w in ww);stable=bool(fit.converged) and np.isfinite(se) and 'not positive definite' not in message.lower();models.append(dict(contrast=label,method=method,N=len(z),P=z.player_id.nunique(),C=z.interval_id.nunique(),estimate=est,SE=se,Wald_low=est-1.96*se,Wald_high=est+1.96*se,P_normal=2*stats.norm.sf(abs(est/se)) if se>0 else np.nan,converged=bool(fit.converged),stable=stable,warnings=message,variance_interval=fit.vcomp[0],variance_player=fit.vcomp[1],variance_residual=fit.scale,boundary=bool(np.min(fit.vcomp)<1e-5)))
   write(f'03_change_contrast/Crossed_REML_{label}_{method}.txt',str(fit.summary())+'\n\nWarnings: '+message)
   if fit.converged:break
  except Exception as e:models.append(dict(contrast=label,method=method,converged=False,stable=False,error=repr(e)))
 print('CONTRAST',label,res['N'],res['P'],res['C'],res['D'],res['CI_low'],res['CI_high'],res['P_raw'],flush=True)
s=pd.DataFrame(summary);mask=s.role.eq('primary');s.loc[mask,'P_Holm_two_primary']=multipletests(s.loc[mask,'P_raw'],method='holm')[1];save('03_change_contrast/Change_Contrast_Records.csv',pd.concat(records,ignore_index=True));save('03_change_contrast/Change_Contrast_Summary.csv',s);save('03_change_contrast/Per_Interval_Change_Contrasts.csv',pd.DataFrame(intervals));save('03_change_contrast/Leave_One_Interval_Out.csv',pd.DataFrame(loo));save('03_change_contrast/Leave_One_Player_Out.csv',pd.DataFrame(lpo));save('03_change_contrast/Crossed_REML_Diagnostics.csv',pd.DataFrame(models));save('03_change_contrast/Robustness_And_Common_Drill_Subsets.csv',pd.DataFrame(sens));np.savez_compressed(O/'10_reproducibility/change_contrast_bootstrap_indices.npz',**ixstore)
archive_code(__file__);print(s.to_string(index=False));print(pd.DataFrame(models).to_string(index=False))
