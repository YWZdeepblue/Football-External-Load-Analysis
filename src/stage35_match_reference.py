from stage35_common import *
d=data('analysis_records');di=d.set_index('record_id');ti=read('01_unified_data/Unified_Training_Activity_Target_Index.csv');q=read('01_unified_data/Strict_Inseason_Drills.csv');ar=read('04_drill_integration/Player_Session_Category_Records.csv');lk=ti[ti.strict_drill_session&ti.actual_target_qualified].copy();assert len(lk)==436
metrics=['td','hsr','sprint','td_per_min','hsr_per_min','sprint_per_min','mii1_distance_rate','mii3_distance_rate','mii5_distance_rate','pl','pl_per_min','mii3_pl_rate'];records=[];peaks=[]
for x in lk.itertuples():
 w=di.loc[x.record_id];m=di.loc[x.match_record_id];cats=ar[ar.record_id.eq(x.record_id)];raw=q[q.whole_record_id.eq(x.record_id)]
 for k in metrics:
  den=m[k];val=w[k];records.append(dict(player_id=x.player_id,interval_id=x.interval_id,event_id=x.event_id,record_id=x.record_id,md_label=x.md_label,target_event_id=x.target_event_id,match_record_id=x.match_record_id,level='whole',category='整课',metric=k,training=val,match=den,ratio=100*val/den if np.isfinite(val) and np.isfinite(den) and den>0 else np.nan,structural_absence=False))
 for ca in cats.to_dict('records'):
  for k in metrics[:9]:
   val=ca[k];den=m[k];records.append(dict(player_id=x.player_id,interval_id=x.interval_id,event_id=x.event_id,record_id=x.record_id,md_label=x.md_label,target_event_id=x.target_event_id,match_record_id=x.match_record_id,level='category',category=ca['category'],metric=k,training=val,match=den,ratio=100*val/den if np.isfinite(val) and np.isfinite(den) and den>0 else np.nan,structural_absence=ca['structural_absence']))
 for win in [1,3,5]:
  k=f'mii{win}_distance';z=raw[raw[k+'_valid']];observed=z[k].max()/win;whole=w[k]/win;match=m[k]/win
  if np.isfinite(observed) and np.isfinite(whole) and np.isfinite(match) and match>0:
   peaks.append(dict(player_id=x.player_id,interval_id=x.interval_id,event_id=x.event_id,record_id=x.record_id,md_label=x.md_label,target_event_id=x.target_event_id,window=win,valid_period_rows=len(z),whole_value=whole,observed_drill_max=observed,match_value=match,whole_match_ratio=100*whole/match,drill_match_ratio=100*observed/match,drill_whole_ratio=100*observed/whole,whole_minus_drill_rate=whole-observed))
rr=pd.DataFrame(records);pp=pd.DataFrame(peaks);save('05_match_reference/Whole_Drill_Actual_Target_Records.csv',rr);save('05_match_reference/Same_Session_Whole_Drill_Peak_Records.csv',pp)
summ=[]
for (md,level,cat,k),g in rr.groupby(['md_label','level','category','metric']):
 z=g[g.ratio.notna()];summ.append(dict(md_label=md,level=level,category=cat,metric=k,N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),targets=z.target_event_id.nunique(),training=z.groupby('target_event_id').training.mean().mean(),match=z.groupby('target_event_id').match.mean().mean(),ratio=z.groupby('target_event_id').ratio.mean().mean(),zero_denominator_rows=int(g.match.eq(0).sum())))
save('05_match_reference/Whole_Drill_Actual_Target_Summary.csv',pd.DataFrame(summ))
peaksm=[]
for (md,win),g in pp.groupby(['md_label','window']):
 a=dict(md_label=md,window=win,N=len(g),P=g.player_id.nunique(),E=g.event_id.nunique(),targets=g.target_event_id.nunique())
 for k in ['whole_match_ratio','drill_match_ratio','drill_whole_ratio','whole_minus_drill_rate']:a[k]=g.groupby('target_event_id')[k].mean().mean()
 peaksm.append(a)
save('05_match_reference/Same_Session_Whole_Drill_Peak_Summary.csv',pd.DataFrame(peaksm))
# A category rate is compared to its own parent whole session only in shared participating records.
rates=[]
for k in ['td_per_min','hsr_per_min','sprint_per_min']:
 a=rr[rr.level.eq('category')&rr.metric.eq(k)&rr.ratio.notna()];b=rr[rr.level.eq('whole')&rr.metric.eq(k)&rr.ratio.notna()][['record_id','ratio']].rename(columns={'ratio':'whole_ratio'});z=a.merge(b,on='record_id',validate='many_to_one')
 for (md,cat),g in z.groupby(['md_label','category']):rates.append(dict(md_label=md,category=cat,metric=k,N=len(g),P=g.player_id.nunique(),E=g.event_id.nunique(),targets=g.target_event_id.nunique(),whole_ratio=g.groupby('target_event_id').whole_ratio.mean().mean(),category_ratio=g.groupby('target_event_id').ratio.mean().mean(),difference=g.assign(diff=g.ratio-g.whole_ratio).groupby('target_event_id')['diff'].mean().mean()))
save('05_match_reference/Same_Session_Category_Rate_Comparisons.csv',pd.DataFrame(rates))
# A named category peak has its own shared-session comparison, rather than duplicating a maximum.
category_peaks=[]
for win in [1,3]:
 k=f'mii{win}_distance_rate';aa=rr[rr.level.eq('category')&rr.metric.eq(k)&rr.ratio.notna()];bb=rr[rr.level.eq('whole')&rr.metric.eq(k)&rr.ratio.notna()][['record_id','ratio']].rename(columns={'ratio':'whole_ratio'});zz=aa.merge(bb,on='record_id',validate='many_to_one')
 for (md,cat),gg in zz.groupby(['md_label','category']):category_peaks.append(dict(md_label=md,category=cat,window=win,N=len(gg),P=gg.player_id.nunique(),E=gg.event_id.nunique(),targets=gg.target_event_id.nunique(),whole_ratio=gg.groupby('target_event_id').whole_ratio.mean().mean(),category_ratio=gg.groupby('target_event_id').ratio.mean().mean(),difference_pp=gg.assign(dd=gg.ratio-gg.whole_ratio).groupby('target_event_id').dd.mean().mean()))
save('05_match_reference/Same_Session_Category_Peak_Comparisons.csv',pd.DataFrame(category_peaks))
# Direct cross-dimension comparison keeps identical three-record sets, retaining the original 97.
orig=data('triad_metric_records');cx=[]
for xx,yy in [('td','mii3_distance_rate'),('td_per_min','mii3_distance_rate'),('pl','mii3_pl_rate'),('pl_per_min','mii3_pl_rate')]:
 a=orig[orig.threshold.eq(45)&orig.metric.eq(xx)];b=orig[orig.threshold.eq(45)&orig.metric.eq(yy)];ids=['record_id','player_id','event_id','record_id_md3','record_id_md1'];z=a.merge(b,on=ids,suffixes=('_x','_y'),validate='one_to_one');z=z[z.match_x.gt(0)&z.match_y.gt(0)]
 for day in ['md3','md1']:
  cx.append(dict(x=xx,y=yy,day=day,N=len(z),P=z.player_id.nunique(),targets=z.event_id.nunique(),x_ratio=z.groupby('event_id')[day+'_ratio_x'].mean().mean(),y_ratio=z.groupby('event_id')[day+'_ratio_y'].mean().mean(),difference_pp=z.assign(dd=z[day+'_ratio_y']-z[day+'_ratio_x']).groupby('event_id').dd.mean().mean()))
save('05_match_reference/Original_Triads_Common_Cross_Dimension.csv',pd.DataFrame(cx))
# Supplement: exact reconstruction residual for independently rounded source period values.
de=read('04_drill_integration/Exact_Distance_Decomposition_Records.csv');bal=[]
for (scope,pid,cid,k),g in de.groupby(['scope','player_id','interval_id','metric']):
 ids=read('04_drill_integration/Whole_Content_Peak_Common_Pairs.csv');z=ids[ids.scope.eq(scope)&ids.player_id.eq(pid)&ids.interval_id.eq(cid)].iloc[0];a=di.loc[z.record_id_md3,k];b=di.loc[z.record_id_md1,k];observed_delta=g.delta.sum();bal.append(dict(scope=scope,player_id=pid,interval_id=cid,metric=k,whole_delta=b-a,observed_drill_delta=observed_delta,rounding_or_report_residual=(b-a)-observed_delta,duration_component=g.duration_component.sum(),rate_component=g.rate_component.sum(),appearance_component=g.appearance_component.sum()))
save('04_drill_integration/Whole_Drill_Decomposition_Reconstruction.csv',pd.DataFrame(bal))
dump('logs/match_integration_summary.json',dict(shared_strict_target_sessions=len(lk),players=lk.player_id.nunique(),training_events=lk.event_id.nunique(),targets=lk.target_event_id.nunique(),peak1_common=len(pp[pp.window.eq(1)]),peak3_common=len(pp[pp.window.eq(3)]),peak5_common=len(pp[pp.window.eq(5)])))
archive_code(__file__);print(json.loads((O/'logs/match_integration_summary.json').read_text()));print(pd.DataFrame(peaksm).to_string(index=False));print(pd.DataFrame(cx).to_string(index=False))
