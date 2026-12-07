from stage35_common import *
from scipy import stats
q=read('01_unified_data/Strict_Inseason_Drills.csv');tr=read('01_unified_data/Inseason_Whole_Sessions.csv');di=tr.set_index('record_id');pk=read('01_unified_data/Strict_Drill_Pair_Keys.csv');cr=read('03_change_contrast/Change_Contrast_Records.csv');tdc=cr[cr.contrast.eq('TD_peak3')&cr.strict_drill_pair];common_ids=set(tdc.record_id_md3)|set(tdc.record_id_md1);cats=sorted(q.drill_category.unique());rows=[]
for rid,g in q.groupby('whole_record_id'):
 b=di.loc[rid]
 for cat in cats:
  z=g[g.drill_category.eq(cat)];a=dict(record_id=rid,player_id=b.player_id,event_id=b.event_id,interval_id=b.interval_id,md_label=b.md_label,category=cat,drill_rows=len(z),structural_absence=not len(z),minutes=z.duration_minutes.sum(),duration_share=100*z.duration_minutes.sum()/b.duration_minutes)
  for k in ['td','hsr','sprint']:
   a[k]=z[k].sum();a[k+'_share']=100*a[k]/b[k] if b[k]>0 else np.nan;a[k+'_per_min']=a[k]/a['minutes'] if a['minutes']>0 else np.nan
  for w in [1,3,5]:
   key=f'mii{w}_distance';a[key+'_rate']=z.loc[z[key+'_valid'],key].max()/w;a[f'peak{w}_valid_rows']=int(z[key+'_valid'].sum())
  rows.append(a)
ar=pd.DataFrame(rows);save('04_drill_integration/Player_Session_Category_Records.csv',ar)
summary=[]
metric=['minutes','duration_share','td','hsr','sprint','td_share','hsr_share','sprint_share','td_per_min','hsr_per_min','sprint_per_min','mii1_distance_rate','mii3_distance_rate','mii5_distance_rate']
for (day,cat),g in ar.groupby(['md_label','category']):
 present=g[g.drill_rows.gt(0)];a=dict(md_label=day,category=cat,N=len(g),P=g.player_id.nunique(),E=g.event_id.nunique(),C=g.interval_id.nunique(),present_records=len(present),present_events=present.event_id.nunique())
 for k in metric:
  zz=g[g[k].notna()];a[k]=zz.groupby('event_id')[k].mean().mean();a[k+'_N']=len(zz);a[k+'_E']=zz.event_id.nunique()
 summary.append(a)
sm=pd.DataFrame(summary);save('04_drill_integration/All_MD_Content_Composition.csv',sm)
decomp=[];wholelinks=[];pairedcats=[]
for scope,keys in [('C_all_strict_107',pk),('C_common_TD_peak',tdc[['player_id','interval_id','record_id_md3','record_id_md1']])]:
 for x in keys.itertuples():
  a=di.loc[x.record_id_md3];b=di.loc[x.record_id_md1];gg3=ar[ar.record_id.eq(x.record_id_md3)].set_index('category');gg1=ar[ar.record_id.eq(x.record_id_md1)].set_index('category');wrow=dict(scope=scope,player_id=x.player_id,interval_id=x.interval_id,record_id_md3=x.record_id_md3,record_id_md1=x.record_id_md1,TD_md3=a.td,TD_md1=b.td,TD_change=100*(b.td/a.td-1),whole_peak_change=100*(b.mii3_distance_rate/a.mii3_distance_rate-1),whole_D=100*(b.mii3_distance_rate/a.mii3_distance_rate-b.td/a.td),duration_change=100*(b.duration_minutes/a.duration_minutes-1),rate_change=100*(b.td_per_min/a.td_per_min-1))
  for cat in cats:
   aa=gg3.loc[cat];bb=gg1.loc[cat]
   for metric_ in ['td','hsr','sprint']:
    delta=bb[metric_]-aa[metric_]
    if aa.minutes>0 and bb.minutes>0:
     dp=.5*(aa[metric_+'_per_min']+bb[metric_+'_per_min'])*(bb.minutes-aa.minutes);rp=.5*(aa.minutes+bb.minutes)*(bb[metric_+'_per_min']-aa[metric_+'_per_min']);switch=0.;state='both_present'
    else:dp=rp=0.;switch=delta;state='appearance_or_disappearance' if aa.minutes+bb.minutes>0 else 'both_absent'
    decomp.append(dict(scope=scope,player_id=x.player_id,interval_id=x.interval_id,category=cat,metric=metric_,md3=aa[metric_],md1=bb[metric_],delta=delta,duration_component=dp,rate_component=rp,appearance_component=switch,state=state))
   pairedcats.append(dict(scope=scope,player_id=x.player_id,interval_id=x.interval_id,category=cat,minutes_md3=aa.minutes,minutes_md1=bb.minutes,TD_share_md3=aa.td_share,TD_share_md1=bb.td_share,HSR_share_md3=aa.hsr_share,HSR_share_md1=bb.hsr_share,rate_md3=aa.td_per_min,rate_md1=bb.td_per_min,peak1_md3=aa.mii1_distance_rate,peak1_md1=bb.mii1_distance_rate,peak3_md3=aa.mii3_distance_rate,peak3_md1=bb.mii3_distance_rate))
   if cat=='对抗与比赛形式':wrow.update(opposition_minutes_change=bb.minutes-aa.minutes,opposition_TD_share_change=bb.td_share-aa.td_share)
  # The highest observed eligible period is not a sum or an allocation of the whole peak.
  for day,rid in [('md3',x.record_id_md3),('md1',x.record_id_md1)]:
   g=q[q.whole_record_id.eq(rid)]
   for w in [1,3]:
    k=f'mii{w}_distance';pp=g[g[k+'_valid']];v=pp[k].max()/w;wholeval=di.loc[rid,k]/w
    wrow[f'drill_peak{w}_{day}']=v;wrow[f'drill_peak{w}_whole_pct_{day}']=100*v/wholeval if wholeval>0 and np.isfinite(v) else np.nan;wrow[f'peak{w}_support_rows_{day}']=len(pp)
  wholelinks.append(wrow)
de=pd.DataFrame(decomp);pc=pd.DataFrame(pairedcats);wl=pd.DataFrame(wholelinks);save('04_drill_integration/Exact_Distance_Decomposition_Records.csv',de);save('04_drill_integration/Paired_Category_Records.csv',pc);save('04_drill_integration/Whole_Content_Peak_Common_Pairs.csv',wl)
ds=[];cs=[]
for (scope,cat,k),g in de.groupby(['scope','category','metric']):
 a=dict(scope=scope,category=cat,metric=k,N=len(g),P=g.player_id.nunique(),C=g.interval_id.nunique())
 for c in ['md3','md1','delta','duration_component','rate_component','appearance_component']:a[c]=g.groupby('interval_id')[c].mean().mean()
 ds.append(a)
for (scope,cat),g in pc.groupby(['scope','category']):
 a=dict(scope=scope,category=cat,N=len(g),P=g.player_id.nunique(),C=g.interval_id.nunique())
 for c in pc.columns[4:]:
  z=g[g[c].notna()];a[c]=z.groupby('interval_id')[c].mean().mean();a[c+'_N']=len(z);a[c+'_C']=z.interval_id.nunique()
 cs.append(a)
save('04_drill_integration/Exact_Distance_Decomposition_Summary.csv',pd.DataFrame(ds));save('04_drill_integration/Paired_Category_Summary.csv',pd.DataFrame(cs))
# Joint associations remain descriptive at six independent intervals.
ass=[]
for scope,g in wl.groupby('scope'):
 for k in ['duration_change','rate_change','opposition_minutes_change','opposition_TD_share_change']:
  zz=g[[k,'whole_D','interval_id','player_id']].dropna();cent=zz[[k,'whole_D']]-zz.groupby('interval_id')[[k,'whole_D']].transform('mean');eq=zz.groupby('interval_id')[[k,'whole_D']].mean();ass.append(dict(scope=scope,x=k,N=len(zz),P=zz.player_id.nunique(),C=zz.interval_id.nunique(),record_Spearman=stats.spearmanr(zz[k],zz.whole_D).statistic,within_interval_Pearson=cent[k].corr(cent.whole_D),interval_equal_Pearson=eq[k].corr(eq.whole_D),inference='descriptive only; six intervals; no independent record P-value'))
save('04_drill_integration/Content_Change_Associations.csv',pd.DataFrame(ass))
# Exact whole-session TD decomposition of time and rate on the 270 common records.
alltd=cr[cr.contrast.eq('TD_peak3')].copy();aa=alltd.record_id_md3.map(di.duration_minutes);bb=alltd.record_id_md1.map(di.duration_minutes);ra=alltd.record_id_md3.map(di.td_per_min);rb=alltd.record_id_md1.map(di.td_per_min);alltd['TD_duration_component']=.5*(ra+rb)*(bb-aa);alltd['TD_rate_component']=.5*(aa+bb)*(rb-ra);alltd['TD_delta']=alltd.total_md1-alltd.total_md3;alltd['decomposition_error']=alltd.TD_delta-alltd.TD_duration_component-alltd.TD_rate_component;assert alltd.decomposition_error.abs().max()<1e-6;save('04_drill_integration/Whole_TD_Time_Rate_Decomposition.csv',alltd)
dump('logs/drill_integration_summary.json',dict(strict_pairs=len(pk),common_TD_peak_pairs=len(tdc),common_players=tdc.player_id.nunique(),common_intervals=tdc.interval_id.nunique(),categories=len(cats),strict_sessions=q.whole_record_id.nunique(),strict_drills=len(q)))
archive_code(__file__);print(json.loads((O/'logs/drill_integration_summary.json').read_text()));print(pd.DataFrame(ds).query("scope=='C_common_TD_peak' and metric=='td'")[['category','N','C','delta','duration_component','rate_component','appearance_component']].round(3).to_string(index=False));print(pd.DataFrame(ass).to_string(index=False))
