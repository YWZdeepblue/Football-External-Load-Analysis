from stage35_common import *
(O/'10_reproducibility').mkdir(parents=True,exist_ok=True)
rr=data('triad_metric_records');metrics=['td','td_per_min','mii3_distance_rate','mii3_pl_rate'];ids=['record_id','player_id','event_id','record_id_md3','record_id_md1'];keyset=None
for k in metrics:
 z=rr[rr.threshold.eq(45)&rr.metric.eq(k)&rr.match.gt(0)];kk=set(map(tuple,z[ids].values));keyset=kk if keyset is None else keyset&kk
assert len(keyset)==89
rec=[];summ=[];indices={}
for level in ['triad_md3','triad_md1','microcycle']:
 if level.startswith('triad'):
  day=level.split('_')[1]
  z=rr[rr.threshold.eq(45)&rr.metric.isin(metrics)].copy();z=z[[tuple(x) in keyset for x in z[ids].values]];z=z.rename(columns={'event_id':'target_event_id'});z['training']=z[day];z['target']=z['match'];z['ratio']=z[day+'_ratio'];z['unit_key']=z['record_id'];nexpected=89
 else:
  cy=data('microcycle_metric_records');z=cy[cy.metric.isin(metrics)&cy.complete_observed&cy.gap_class.eq('regular_5to8')&cy.target_competition.eq('CSL')&cy.target_minutes.ge(45)&cy.exposure.notna()&cy.target_value.gt(0)].copy();assert z.groupby('metric').size().eq(59).all();z['training']=z.exposure;z['target']=z.target_value;z['ratio']=100*z.training/z.target;z['unit_key']=z.cycle_id+'|'+z.player_id;nexpected=59
 clusterids=sorted(z.target_event_id.unique());rng=np.random.default_rng(SEED+(91 if level=='microcycle' else 89));ix=rng.integers(0,len(clusterids),(5000,len(clusterids)),dtype=np.int32);indices[level]=ix
 for k,g in z.groupby('metric'):
  eq=g.groupby('target_event_id').ratio.mean().reindex(clusterids);ci=np.quantile(eq.to_numpy()[ix].mean(axis=1),[.025,.975]);summ.append(dict(level=level,metric=k,N=len(g),P=g.player_id.nunique(),targets=g.target_event_id.nunique(),ratio=eq.mean(),CI_low=ci[0],CI_high=ci[1],training=g.groupby('target_event_id').training.mean().mean(),match=g.groupby('target_event_id').target.mean().mean(),bootstrap_draws=5000,index_sha256=hashlib.sha256(ix.tobytes()).hexdigest()))
  for x in g.itertuples():rec.append(dict(level=level,metric=k,unit_key=x.unit_key,player_id=x.player_id,target_event_id=x.target_event_id,training=x.training,match=x.target,ratio=x.ratio))
  if k in ['mii3_distance_rate','mii3_pl_rate']:
   # Algebraically identical raw-window version, with the very same resampling indices.
   rawratio=100*(3*g.training)/(3*g.target);raw_eq=g.assign(rawratio=rawratio).groupby('target_event_id').rawratio.mean().reindex(clusterids);rawci=np.quantile(raw_eq.to_numpy()[ix].mean(axis=1),[.025,.975]);assert np.allclose(ci,rawci,atol=1e-10)
save('05_match_reference/Common_Multidimensional_Reference_Records.csv',pd.DataFrame(rec));save('05_match_reference/Common_Multidimensional_Reference_Summary.csv',pd.DataFrame(summ));np.savez_compressed(O/'10_reproducibility/common_reference_indices.npz',**indices)
archive_code(__file__);print(pd.DataFrame(summ).round(4).to_string(index=False))
