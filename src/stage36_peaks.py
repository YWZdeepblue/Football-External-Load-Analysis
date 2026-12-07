"""Prespecified supplementary window analyses; reads frozen Stage35 only."""
from stage36_common import *
from scipy import stats
from statsmodels.stats.multitest import multipletests
from openpyxl import load_workbook

tr=read('01_unified_data/Inseason_Whole_Sessions.csv')
d=frozen('analysis_records'); di=d.set_index('record_id')
q=read('01_unified_data/Strict_Inseason_Drills.csv')
raw=pd.read_csv(B/'02_full_season_drill_data/All_Original_Named_Drills.csv',low_memory=False)
lk=read('01_unified_data/Unified_Training_Activity_Target_Index.csv')
keys=frozen('md3_md1_pair_keys')
pr=frozen('paired_records')
metric_keys=[f'mii{w}_{s}_rate' for s in ['distance','pl'] for w in [1,3,5]]
availability=[]
match=d[d.event_type.eq('match')&d.competition.eq('CSL')]
for scope,g in [('all_training',d[d.event_type.eq('training')]),('preseason_training',d[d.event_type.eq('training')&~d.inseason]),('inseason_training',tr),('CSL_all',match),('CSL_ge45',match[match.duration_minutes.ge(45)])]:
    for k in metric_keys:
        z=g[g[k].notna()&g[k].ge(0)]
        availability.append(dict(level='whole',scope=scope,metric=k,unit='m/min' if 'distance' in k else 'AU/min',window=int(k[3]),N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),C=z.interval_id.nunique(),source_field=k.replace('_rate',''),source_sheet='最大强度时刻',definition='源报告最大固定时长窗口原量除以窗口分钟数；连续滚动算法、步长和滤波未独立核实'))
for scope,g in [('all_original',raw),('inseason_original',raw[raw.inseason]),('inseason_strict',q)]:
    for k in metric_keys:
        base=k.replace('_rate','');z=g[g[base+'_valid'].fillna(False)]
        availability.append(dict(level='drill',scope=scope,metric=k,unit='m/min' if 'distance' in k else 'AU/min',window=int(k[3]),N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),C=z.interval_id.nunique(),whole_records=z.whole_record_id.nunique(),source_field=base,source_sheet='队员各环节概况及独立环节强度工作表',definition='源环节字段；持续时间达到窗口、非负且不超过整课同窗，跑动窗口不超过环节TD+1m'))
av=pd.DataFrame(availability);save('03_supplementary/tables/Peak_Availability.csv',av)
# Direct raw-source header evidence is retained in the private provenance archive.
# All MD descriptions. Activity means represent independent sessions.
md=[]
for (day,g) in tr.groupby('md_label'):
    for k in metric_keys:
        z=g[g[k].notna()];e=z.groupby('event_id')[k].mean()
        md.append(dict(md_label=day,metric=k,N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),C=z.interval_id.nunique(),event_equal_mean=e.mean(),event_SD=e.std(),record_mean=z[k].mean(),record_SD=z[k].std(),median=z[k].median(),q25=z[k].quantile(.25),q75=z[k].quantile(.75)))
save('03_supplementary/tables/Peak_All_MD.csv',pd.DataFrame(md))
def infer(z,column='D'):
    z=z.dropna(subset=[column]);y=z[column].to_numpy(float);n=len(z);P=z.player_id.nunique();C=z.interval_id.nunique()
    if not n:return dict(N=0,P=0,C=0,estimate=np.nan,CI_low=np.nan,CI_high=np.nan,P_raw=np.nan)
    nc=z.groupby('interval_id')[column].transform('count').to_numpy(float);w=1/nc;mu=np.sum(w*y)/w.sum();sc=w*(y-mu)
    def component(group):
        v=pd.Series(sc).groupby(pd.factorize(group)[0]).sum();G=len(v)
        return G/(G-1)*np.sum(v.to_numpy()**2)/(w.sum()**2) if G>1 else np.nan
    vp=component(z.player_id.to_numpy());vc=component(z.interval_id.to_numpy());vi=component((z.player_id+'|'+z.interval_id).to_numpy());var=vp+vc-vi;df=min(P,C)-1
    se=np.sqrt(var) if np.isfinite(var) and var>0 else np.nan;crit=stats.t.ppf(.975,df) if df>0 else np.nan
    return dict(N=n,P=P,C=C,estimate=mu,SE=se,CI_low=mu-crit*se,CI_high=mu+crit*se,P_raw=2*stats.t.sf(abs(mu/se),df) if se>0 else np.nan,df=df,variance_player=vp,variance_interval=vc,variance_intersection=vi,variance_two_way=var)
pair_results=[];pair_rows=[];loo=[];win_direct=[]
ids=['player_id','interval_id','record_id_md3','record_id_md1']
for family,total in [('running','td'),('mechanical','pl')]:
    sig='distance' if family=='running' else 'pl';base=pr[pr.metric.eq(total)][ids+['md3','md1']].rename(columns={'md3':'total_md3','md1':'total_md1'})
    allsets={}
    for w in [1,3,5]:
        k=f'mii{w}_{sig}_rate';pk=pr[pr.metric.eq(k)][ids+['md3','md1']].rename(columns={'md3':'peak_md3','md1':'peak_md1'})
        z=base.merge(pk,on=ids,validate='one_to_one');z=z[z.total_md3.gt(0)&z.peak_md3.gt(0)].copy()
        z['total_change']=100*(z.total_md1/z.total_md3-1);z['peak_change']=100*(z.peak_md1/z.peak_md3-1);z['D']=z.peak_change-z.total_change
        z['metric']=k;z['family']=family;z['window']=w;allsets[w]=z
    shared=set.intersection(*[set(map(tuple,z[ids].values)) for z in allsets.values()])
    for cohort in ['window_specific','all_three_windows_common']:
        sets={w:z.copy() if cohort=='window_specific' else z[[tuple(x) in shared for x in z[ids].values]].copy() for w,z in allsets.items()}
        for w,z in sets.items():
            a=infer(z);eq=z.groupby('interval_id')[['total_change','peak_change','total_md3','total_md1','peak_md3','peak_md1']].mean().mean()
            a.update(family=family,window=w,cohort=cohort,**eq.to_dict());pair_results.append(a);z['cohort']=cohort;pair_rows.append(z)
            for cid in z.interval_id.unique():loo.append(dict(family=family,window=w,cohort=cohort,**infer(z[~z.interval_id.eq(cid)])))
        if cohort=='all_three_windows_common':
            for a,b in [(1,3),(3,5),(1,5)]:
                zz=sets[a][ids+['peak_change']].merge(sets[b][ids+['peak_change']],on=ids,suffixes=('_a','_b'));zz['D']=zz.peak_change_b-zz.peak_change_a
                win_direct.append(dict(family=family,window_a=a,window_b=b,contrast='peak_change_b_minus_a',**infer(zz)))
ps=pd.DataFrame(pair_results)
for cohort,g in ps.groupby('cohort'):
    ps.loc[g.index,'P_Holm_six_window_tests']=multipletests(g.P_raw,method='holm')[1]
wd=pd.DataFrame(win_direct)
wd['P_Holm_six_window_differences']=multipletests(wd.P_raw,method='holm')[1]
save('03_supplementary/tables/Peak_Window_Paired.csv',ps)
save('03_supplementary/tables/Peak_Window_Direct_Differences.csv',wd)
save('06_reproducibility/internal/Peak_Paired_Records.csv',pd.concat(pair_rows,ignore_index=True))
save('03_supplementary/tables/Peak_Window_LOO.csv',pd.DataFrame(loo).groupby(['family','window','cohort']).agg(estimate_min=('estimate','min'),estimate_max=('estimate','max'),lowest_CI_low=('CI_low','min'),highest_CI_high=('CI_high','max')).reset_index())
# Exact reproduction of frozen primary values without replacing the existing tests.
old=read('03_change_contrast/Change_Contrast_Summary.csv')
for fam,label in [('running','TD_peak3'),('mechanical','PL_peak3')]:
    a=ps[ps.family.eq(fam)&ps.window.eq(3)&ps.cohort.eq('window_specific')].iloc[0];b=old[old.contrast.eq(label)].iloc[0]
    assert all(np.isclose(a[x],b[y],atol=1e-9) for x,y in [('N','N'),('estimate','D'),('CI_low','CI_low'),('CI_high','CI_high'),('P_raw','P_raw')])
# All eligible actual-target sessions, not confined to the MD-3 / MD-1 triads.
records=[]
for x in lk[lk.actual_target_qualified].itertuples():
    t=di.loc[x.record_id];m=di.loc[x.match_record_id]
    for k in metric_keys:
        if pd.notna(t[k]) and pd.notna(m[k]) and m[k]>0:
            records.append(dict(level='session',record_id=x.record_id,player_id=x.player_id,event_id=x.event_id,interval_id=x.interval_id,target_event_id=x.target_event_id,md_label=x.md_label,metric=k,training=t[k],match=m[k],ratio=100*t[k]/m[k],window=int(k[3]),complete_peak_sessions=True))
cy=frozen('microcycle_metric_records')
basecy=cy[cy.metric.isin(metric_keys)&cy.complete_observed&cy.gap_class.eq('regular_5to8')&cy.target_competition.eq('CSL')&cy.target_minutes.ge(45)&cy.exposure.notna()&cy.target_value.gt(0)]
for x in basecy.itertuples():
    records.append(dict(level='microcycle',record_id=x.cycle_id+'|'+x.player_id,player_id=x.player_id,event_id=None,interval_id=x.cycle_id,target_event_id=x.target_event_id,md_label='cycle_5to8',metric=x.metric,training=x.exposure,match=x.target_value,ratio=100*x.exposure/x.target_value,window=int(x.metric[3]),complete_peak_sessions=x.valid_sessions==x.sessions,sessions=x.sessions,valid_sessions=x.valid_sessions))
rr=pd.DataFrame(records);out=[]
for cohort in ['window_specific','all_three_windows_common','all_sessions_peak_complete']:
    z=rr.copy()
    if cohort=='all_sessions_peak_complete':z=z[z.complete_peak_sessions]
    if cohort=='all_three_windows_common':
        z['family']=z.metric.str.contains('distance').map({True:'running',False:'mechanical'})
        support=z.groupby(['level','record_id','family']).window.transform('nunique');z=z[support.eq(3)]
    for (level,day,k),g in z.groupby(['level','md_label','metric']):
        eq=g.groupby('target_event_id').ratio.mean();J=len(eq);seed=SEED+int(hashlib.sha256((level+day+k+cohort).encode()).hexdigest()[:7],16);ix=np.random.default_rng(seed).integers(0,J,(5000,J));ci=np.quantile(eq.to_numpy()[ix].mean(axis=1),[.025,.975]) if J>=2 else [np.nan,np.nan]
        out.append(dict(level=level,md_label=day,metric=k,window=int(k[3]),cohort=cohort,N=len(g),P=g.player_id.nunique(),E=g.event_id.nunique(),targets=J,ratio=eq.mean(),CI_low=ci[0],CI_high=ci[1],player_equal_ratio=g.groupby('player_id').ratio.mean().mean(),median=g.ratio.median(),q25=g.ratio.quantile(.25),q75=g.ratio.quantile(.75),fully_observed_peak_records=int(g.complete_peak_sessions.sum()),bootstrap_draws=5000,CI_scope='目标比赛聚类，当前球员条件区间；单目标不计算区间'))
save('03_supplementary/tables/Peak_Training_Match.csv',pd.DataFrame(out));save('06_reproducibility/internal/Peak_Training_Match_Records.csv',rr)
write('03_supplementary/Peak_Window_Availability_Audit.md','# 峰值时间窗口可用性核查\n\n整课峰值来自源报告最大强度时刻工作表，原字段为窗口累计距离或PL，除以窗口分钟数得到m/min或AU/min。源报告未提供连续时间序列、滑窗步长、边界处理或滤波参数，因此保留报告峰值定义，不声称已独立复算滚动算法。环节与整课分别核查，未以整课值替代环节缺失。\n\n'+mdtable(av[['level','scope','metric','N','P','E']])+'\n\n严格环节5分钟距离和所有PL窗口均无有效记录。未推算、插值或补造相应峰值。原始字段、工作表、单元格来源另存于受控追溯区；公开表仅给字段及结构说明。\n')
write('03_supplementary/Peak_Window_Paired_Comparison.md','# 多时间窗口的共同配对检验\n\nD为峰值相对变化减累计量相对变化，单位为百分点。主估计先区间内球员等权，再区间间等权；球员和区间双向CR1聚类，t参考自由度min(P,C)−1。每个样本口径的六项窗口检验单独Holm校正，95%CI为逐项区间。正文3分钟的两项Holm家族和原数值保持原样。全窗口共同子样本用于区分窗口选择与样本变化。\n\n'+mdtable(ps[['family','window','cohort','N','P','C','total_change','peak_change','estimate','CI_low','CI_high','P_raw','P_Holm_six_window_tests']])+'\n\n'+mdtable(wd)+'\n\n窗口间直接差为后一个窗口的峰值相对变化减前一个窗口。相关检验为补充敏感性，不改变正文预先固定的3分钟主要窗口。\n')
write('03_supplementary/Peak_Window_Training_Match_Results.md','# 多时间窗口与实际目标比赛\n\n所有比值均为同人同窗训练/实际目标比赛×100，先目标内球员、再目标间等权。单课覆盖全部有数据的MD；微周期限常规5—8天完整观测集合，按最高有效课峰值比较。另列每课同窗峰值全部有效的严格集合。目标聚类5000次条件区间不完整处理同人跨目标相关；单目标仅报告描述值。完整结果见Peak_Training_Match表，S3采用全窗口共同集合。\n\n'+mdtable(pd.DataFrame(out).query("cohort=='all_three_windows_common' and md_label in ['MD-4','MD-3','MD-2','MD-1','cycle_5to8']")[['level','md_label','metric','N','P','targets','ratio','CI_low','CI_high']])+'\n')
dump('06_reproducibility/internal/Peak_Analysis_Summary.json',dict(availability=av.to_dict('records'),paired=ps.to_dict('records'),window_differences=wd.to_dict('records'),core_reproduced=True))
print('PEAK ANALYSES COMPLETE')
print(ps[['family','window','cohort','N','P','C','estimate','CI_low','CI_high','P_Holm_six_window_tests']].round(5).to_string(index=False))
