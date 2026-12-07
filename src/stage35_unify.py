from stage35_common import *
d=data('analysis_records');t=d[d.event_type.eq('training')].copy();ti=t[t.inseason].copy();q=pd.read_csv(B/'02_full_season_drill_data/Qualified_Training_Drills.csv',low_memory=False);q=q[q.inseason].copy();reg=data('observed_interval_registry');keys=data('md3_md1_pair_keys');tri=data('triad_keys_ge45');cy=data('microcycle_metric_records');cov=pd.read_csv(B/'03_coverage_and_qc/126_Training_Event_Coverage.csv');links=pd.read_csv(B/'04_microcycle_connection/Target_Match_Drill_Connection.csv');strict=set(q.whole_record_id)
assert (t.event_id.nunique(),len(t),ti.event_id.nunique(),len(ti))==(158,3119,126,2466)
assert (q.event_id.nunique(),q.whole_record_id.nunique(),len(q))==(84,1610,5711)
assert (len(keys),keys.player_id.nunique(),keys.interval_id.nunique())==(273,31,17)
assert (len(tri),tri.player_id.nunique(),tri.event_id.nunique())==(97,21,12)
core=cy[cy.metric.eq('td')&cy.complete_observed&cy.gap_class.eq('regular_5to8')&cy.target_competition.eq('CSL')&cy.target_minutes.ge(45)&cy.exposure.notna()&cy.target_value.gt(0)]
assert (len(core),core.player_id.nunique(),core.target_event_id.nunique())==(59,18,8)
pk=keys[keys.record_id_md3.isin(strict)&keys.record_id_md1.isin(strict)].copy();assert len(pk)==107
ti['strict_drill_session']=ti.record_id.isin(strict);ti['cohort']='A_all_qualified_whole_sessions';ti.loc[ti.strict_drill_session,'cohort']='B_strict_drill_whole_sessions';ti['C_strict_pair_session']=ti.record_id.isin(set(pk.record_id_md3)|set(pk.record_id_md1))
target=[];idx=d.set_index('record_id')
for x in ti.itertuples():
 rr=reg[reg.player_id.eq(x.player_id)&reg.cycle_id.eq(x.interval_id)];eid=rr.iloc[0].target_event_id if len(rr)==1 else None
 mm=d[d.player_id.eq(x.player_id)&d.event_id.eq(eid)&d.event_type.eq('match')&d.competition.eq('CSL')&d.duration_minutes.ge(45)];assert len(mm)<=1
 m=mm.iloc[0] if len(mm)==1 else None
 target.append(dict(record_id=x.record_id,player_id=x.player_id,event_id=x.event_id,event_date=x.event_date,md_label=x.md_label,interval_id=x.interval_id,position_code=x.position_code,strict_drill_session=x.strict_drill_session,strict_pair_session=x.C_strict_pair_session,target_event_id=eid,match_record_id=m.record_id if m is not None else None,actual_target_qualified=m is not None,target_minutes=m.duration_minutes if m is not None else None))
target=pd.DataFrame(target);save('01_unified_data/Unified_Training_Activity_Target_Index.csv',target);save('01_unified_data/Inseason_Whole_Sessions.csv',ti);save('01_unified_data/Strict_Inseason_Drills.csv',q);save('01_unified_data/Strict_Drill_Pair_Keys.csv',pk[['player_id','interval_id','record_id_md3','record_id_md1']]);save('01_unified_data/Historical_59_Microcycles.csv',core)
qq=q.merge(target[['record_id','target_event_id','match_record_id','actual_target_qualified']],left_on='whole_record_id',right_on='record_id',how='left',validate='many_to_one');save('01_unified_data/Unified_Player_Drill_Target_Index.csv',qq[['player_id','event_id','event_date','md_label','interval_id','whole_record_id','source_id','source_sheet','source_row','drill_id','block_index','original_label','drill_category','duration_minutes','target_event_id','match_record_id','actual_target_qualified']])
cs=[]
for name,z,unit,ec,cc in [('全季整课',t,'球员整课','event_id','interval_id'),('季中整课A',ti,'球员整课','event_id','interval_id'),('严格分段整课B',ti[ti.strict_drill_session],'球员整课','event_id','interval_id'),('MD3_MD1整课配对',keys,'同人区间配对',None,'interval_id'),('严格分段配对C',pk,'同人区间配对',None,'interval_id'),('原实际目标三联',tri,'球员目标三联','event_id','interval_id'),('原完整观测微周期',core,'球员目标微周期','target_event_id','cycle_id'),('季中严格环节',q,'球员环节','event_id','interval_id')]:
 cs.append(dict(sample=name,observation_unit=unit,N=len(z),players=z.player_id.nunique(),events_or_targets=z[ec].nunique() if ec else pd.concat([z.event_id_md3,z.event_id_md1]).nunique(),intervals=z[cc].nunique()))
save('01_unified_data/Sample_Hierarchy_Check.csv',pd.DataFrame(cs));save('01_unified_data/Stage34_Event_Coverage.csv',cov)
# The historical script copied the identity mapping for internal review. Models read position_code from analysis_records.
assert set(d.position_code.dropna())==set(POS)
dump('logs/unified_data_summary.json',dict(all_training_records=3119,all_training_events=158,inseason_records=2466,inseason_events=126,strict_whole_records=1610,strict_events=84,strict_drill_records=5711,primary_pairs=273,strict_drill_pairs=107,triads=97,microcycles=59,all_MD_actual_target_records=int(target.actual_target_qualified.sum()),all_MD_actual_targets=target.loc[target.actual_target_qualified,'target_event_id'].nunique()))
write('09_review_reports/Common_Sample_and_Repeated_Observation_Check.md','# 共同样本与观测层级\n\n'+mdtable(pd.DataFrame(cs))+'\n\nA保留全部2466条季中整课，各指标单独判断；B为其中1610条严格分段整课；C为107组原273配对中两课均属B的交集。球员、活动、区间和目标键均来自既有核实索引。环节行不当作独立课或独立区间，AM单人登记描述，DM/CM为一个合并类。新增目标匹配不代替原97三联或59微周期。\n')
archive_code(__file__);print(pd.DataFrame(cs).to_string(index=False));print(json.loads((O/'logs/unified_data_summary.json').read_text()))
