from stage36_common import *
from scipy import stats
from statsmodels.stats.multitest import multipletests
raw=pd.read_csv(B/'02_full_season_drill_data/All_Original_Named_Drills.csv',low_memory=False)
q=read('01_unified_data/Strict_Inseason_Drills.csv');d=frozen('analysis_records').set_index('record_id')
lk=read('01_unified_data/Unified_Training_Activity_Target_Index.csv').set_index('record_id')

def classify(label):
    s=re.sub(r'\s+','',str(label)).lower().replace('vs','v').replace('ｖ','v')
    parts=re.findall(r'(\d{1,2})v(\d{1,2})',s)
    allnums=re.findall(r'\d+',s)
    rec=dict(original_label=label,team_a=None,team_b=None,base_players=None,additional_roles=None,format_code='未明确分类',number_group='未明确分类',equal_teams=False,primary_eligible=False,area_per_player=None,pitch_length=None,pitch_width=None,work_rest=None)
    if not parts:
        rec['classification_basis']='名称没有明确对抗人数；不按模拟比赛、小场或半场名称推断人数或面积';return rec
    if len(parts)!=1 or re.search(r'\dv\dv\d|转\d|;|；',s):
        rec['classification_basis']='多个或转换人数阶段，保持复合形式；不拆分同一GPS环节';return rec
    a,b=map(int,parts[0]);rec.update(team_a=a,team_b=b,base_players=a+b,equal_teams=a==b,format_code=str(label))
    if a!=b:
        rec['classification_basis']='明确非对称对抗人数，另列；不并入对称规模比较';return rec
    rec['number_group']='每队1—4人' if a<=4 else '每队5—8人' if a<=8 else '每队9—11人' if a<=11 else '其他明确人数'
    if '+' in s or '=' in s or re.search(r'gk|门将',s):
        rec['additional_roles']=s[re.search(r'\dv\d+',s).end():]
        rec['format_code']=str(label);rec['classification_basis']='基本双方人数明确，附加角色身份/轮换未全核实；保留独立原名，排除主要规模比较';return rec
    rec['primary_eligible']=True;rec['classification_basis']='原始环节明确对称双方人数；按每队1—4、5—8、9—11人的预先操作性分层，不表示场地大小或通用阈值'
    return rec

dictionary=pd.DataFrame([classify(s) for s in sorted(raw[raw.drill_category.eq('对抗与比赛形式')].original_label.dropna().unique())])
for i,x in dictionary.iterrows():
    z=raw[raw.original_label.eq(x.original_label)];zz=q[q.original_label.eq(x.original_label)]
    dictionary.loc[i,'raw_rows']=len(z);dictionary.loc[i,'inseason_raw_rows']=int(z.inseason.sum());dictionary.loc[i,'strict_rows']=len(zz);dictionary.loc[i,'strict_events']=zz.event_id.nunique();dictionary.loc[i,'strict_players']=zz.player_id.nunique();dictionary.loc[i,'strict_intervals']=zz.interval_id.nunique()
save('03_supplementary/tables/Game_Format_Dictionary.csv',dictionary)
# Omit the audit export of source filenames and private workbook snippets.
g=q[q.drill_category.eq('对抗与比赛形式')].merge(dictionary[['original_label','number_group','format_code','primary_eligible','classification_basis']],on='original_label',validate='many_to_one')
rows=[]
# A player-session-format is the analysis unit; repeated ordinal stages stay distinct in source.
for (rid,grp,form,eligible),z in g.groupby(['whole_record_id','number_group','format_code','primary_eligible'],dropna=False):
    w=d.loc[rid];a=dict(record_id=rid,player_id=w.player_id,event_id=w.event_id,interval_id=w.interval_id,md_label=w.md_label,number_group=grp,format_code=form,primary_eligible=eligible,drill_rows=len(z),duration_minutes=z.duration_minutes.sum(),vmax=z.vmax.max())
    for k in ['td','hsr','sprint']:
        a[k]=z[k].sum(min_count=1);a[k+'_per_min']=a[k]/a['duration_minutes'];a[k+'_share']=100*a[k]/w[k] if w[k]>0 else np.nan
    for win in [1,3,5]:
        k=f'mii{win}_distance';valid=z[z[k+'_valid']];a[k+'_rate']=valid[k].max()/win
    rows.append(a)
ar=pd.DataFrame(rows);save('06_reproducibility/internal/Game_Player_Session_Format.csv',ar)
# Combine exact forms only inside prespecified number groups for the primary supplementary view.
grouped=[]
for (rid,grp),z in g[g.primary_eligible].groupby(['whole_record_id','number_group']):
    w=d.loc[rid];a=dict(record_id=rid,player_id=w.player_id,event_id=w.event_id,interval_id=w.interval_id,md_label=w.md_label,number_group=grp,drill_rows=len(z),duration_minutes=z.duration_minutes.sum(),vmax=z.vmax.max())
    for k in ['td','hsr','sprint']:
        a[k]=z[k].sum(min_count=1);a[k+'_per_min']=a[k]/a['duration_minutes'];a[k+'_share']=100*a[k]/w[k] if w[k]>0 else np.nan
    for win in [1,3,5]:
        k=f'mii{win}_distance';a[k+'_rate']=z.loc[z[k+'_valid'],k].max()/win
    grouped.append(a)
gr=pd.DataFrame(grouped);save('06_reproducibility/internal/Game_Player_Session_Number_Group.csv',gr)
metrics=['duration_minutes','td','hsr','sprint','td_per_min','hsr_per_min','sprint_per_min','vmax','mii1_distance_rate','mii3_distance_rate','mii5_distance_rate','td_share','hsr_share','sprint_share']
sm=[]
for level,frame,key in [('number_group',gr,'number_group'),('exact_form',ar,'format_code')]:
    for label,z in frame.groupby(key):
        for metric in metrics:
            zz=z[z[metric].notna()];eq=zz.groupby('event_id')[metric].mean();E=len(eq)
            if E>=3:
                seed=SEED+int(hashlib.sha256((level+label+metric).encode()).hexdigest()[:6],16);ix=np.random.default_rng(seed).integers(0,E,(5000,E));lo,hi=np.quantile(eq.to_numpy()[ix].mean(axis=1),[.025,.975])
            else:lo=hi=np.nan
            sm.append(dict(level=level,format=label,metric=metric,N=len(zz),P=zz.player_id.nunique(),E=E,C=zz.interval_id.nunique(),event_equal_mean=eq.mean(),event_SD=eq.std(),median=zz[metric].median(),q25=zz[metric].quantile(.25),q75=zz[metric].quantile(.75),CI_low=lo,CI_high=hi,CI_method='活动聚类5000次条件区间；少于3活动不计算'))
summary=pd.DataFrame(sm);save('03_supplementary/tables/Game_Format_Results.csv',summary)
# Within-player, same-session comparisons avoid MD/date confounding where common support exists.
pa=[];pairrec=[]
def infer(z):
    n=len(z);P=z.player_id.nunique();C=z.interval_id.nunique();w=1/z.groupby('interval_id').D.transform('count').to_numpy(float);y=z.D.to_numpy();mu=np.sum(w*y)/w.sum();score=w*(y-mu)
    def part(group):
        s=pd.Series(score).groupby(pd.factorize(group)[0]).sum();G=len(s)
        return G/(G-1)*np.sum(s.to_numpy()**2)/w.sum()**2 if G>1 else np.nan
    var=part(z.player_id.to_numpy())+part(z.interval_id.to_numpy())-part((z.player_id+'|'+z.interval_id).to_numpy());se=np.sqrt(var) if var>0 else np.nan;df=min(P,C)-1;crit=stats.t.ppf(.975,df)
    return dict(estimate=mu,SE=se,CI_low=mu-crit*se,CI_high=mu+crit*se,P_raw=2*stats.t.sf(abs(mu/se),df) if se>0 else np.nan,df=df)
labels=['每队1—4人','每队5—8人','每队9—11人']
for a,b in [(labels[0],labels[1]),(labels[0],labels[2]),(labels[1],labels[2])]:
    aa=gr[gr.number_group.eq(a)];bb=gr[gr.number_group.eq(b)]
    for k in ['td_per_min','hsr_per_min','sprint_per_min','mii1_distance_rate','mii3_distance_rate']:
        z=aa[['record_id','player_id','event_id','interval_id',k]].merge(bb[['record_id',k]],on='record_id',suffixes=('_a','_b'),validate='one_to_one').dropna(subset=[k+'_a',k+'_b']);z['D']=z[k+'_b']-z[k+'_a']
        support=dict(N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),C=z.interval_id.nunique());ok=support['E']>=3 and support['C']>=3 and support['P']>=8
        est=z.groupby('event_id').D.mean().mean()
        res=infer(z) if ok else dict(estimate=est,SE=np.nan,CI_low=np.nan,CI_high=np.nan,P_raw=np.nan)
        pa.append(dict(group_a=a,group_b=b,metric=k,**support,**{x:y for x,y in res.items() if x not in ['N','P','C']},inference='双向聚类，区间等权，同人同课共同集合' if ok else '共同活动或区间不足，仅描述差值，无显著性推断'))
        if len(z):pairrec.append(z.assign(group_a=a,group_b=b,metric=k))
pairs=pd.DataFrame(pa);mask=pairs.P_raw.notna();pairs.loc[mask,'P_Holm_valid_comparisons']=multipletests(pairs.loc[mask,'P_raw'],method='holm')[1] if mask.any() else []
save('03_supplementary/tables/Game_Format_Within_Session.csv',pairs)
if pairrec:save('06_reproducibility/internal/Game_Format_Within_Session_Records.csv',pd.concat(pairrec,ignore_index=True))
joint=[]
for x in gr.itertuples():
    l=lk.loc[x.record_id]
    if not l.actual_target_qualified:continue
    m=d.loc[l.match_record_id]
    for k in ['td','hsr','sprint','td_per_min','hsr_per_min','sprint_per_min','vmax','mii1_distance_rate','mii3_distance_rate','mii5_distance_rate']:
        v=getattr(x,k);den=m[k]
        if pd.notna(v) and pd.notna(den) and den>0:joint.append(dict(number_group=x.number_group,player_id=x.player_id,record_id=x.record_id,event_id=x.event_id,interval_id=x.interval_id,target_event_id=l.target_event_id,md_label=x.md_label,metric=k,training=v,match=den,ratio=100*v/den))
jr=pd.DataFrame(joint);js=[]
for scope,df in [('all_MD',jr),('by_MD',jr)]:
    gb=df.groupby(['number_group','metric']) if scope=='all_MD' else df.groupby(['number_group','metric','md_label'])
    for key,z in gb:
        eq=z.groupby('target_event_id').ratio.mean();J=len(eq)
        if J>=3:
            seed=SEED+int(hashlib.sha256(str(key).encode()).hexdigest()[:6],16);ix=np.random.default_rng(seed).integers(0,J,(5000,J));lo,hi=np.quantile(eq.to_numpy()[ix].mean(axis=1),[.025,.975])
        else:lo=hi=np.nan
        js.append(dict(scope=scope,number_group=key[0],metric=key[1],md_label='all_MD' if scope=='all_MD' else key[2],N=len(z),P=z.player_id.nunique(),E=z.event_id.nunique(),C=z.interval_id.nunique(),targets=J,ratio=eq.mean(),CI_low=lo,CI_high=hi,median=z.ratio.median(),q25=z.ratio.quantile(.25),q75=z.ratio.quantile(.75),CI_scope='目标聚类条件区间；少于3目标不计算'))
save('03_supplementary/tables/Game_Format_Training_Match.csv',pd.DataFrame(js));save('06_reproducibility/internal/Game_Format_Training_Match_Records.csv',jr)
coverage=gr.groupby('number_group').agg(N=('record_id','size'),P=('player_id','nunique'),E=('event_id','nunique'),C=('interval_id','nunique')).reset_index();save('03_supplementary/tables/Game_Format_Support.csv',coverage)
write('03_supplementary/Game_Format_Peak_Comparison.md','# 明确人数对抗形式的负荷比较\n\n依据原始名称的真实双方人数建立操作性分组：每队1—4、5—8及9—11人。分组用于描述人数规模，不代表场地大小。对称双方且无附加角色、复合转换的环节进入主要比较；附加自由人/门将角色、不对称及转换形式保留确切原名和独立描述。场地长宽、人均面积、完整组数和工作间歇尚无可核实量值，不据半场、小场或模拟比赛推定。\n\n'+mdtable(coverage)+'\n\n同球员同训练课同人数组先累计时长与距离，速率为总距离/总时间，峰值为最高有效同窗。描述估计活动内球员、活动间等权；条件95%CI仅在至少3活动时给出。不同人数组的整体均值受MD、时长、任务目标和参与选择影响。严格同人同课对照另列，至少3活动、3区间和8名球员才实施双向聚类推断，其余不计算P值。\n\n'+mdtable(summary.query("level=='number_group' and metric in ['duration_minutes','td','hsr','sprint','td_per_min','hsr_per_min','mii1_distance_rate','mii3_distance_rate']")[['format','metric','N','P','E','C','event_equal_mean','CI_low','CI_high']])+'\n\n'+mdtable(pairs)+'\n')
write('03_supplementary/Game_Format_Training_Match_Comparison.md','# 明确人数对抗形式与实际目标比赛\n\n仅连接同一球员实际目标比赛Duration≥45min的有效指标，使用相同单位、相同峰值窗口。个人比值后目标内球员、目标间等权；95%CI为目标聚类5000次的条件区间，少于3目标仅描述。各人数组使用各自有效集合，比较不解释为控制任务条件后的规模效应。\n\n'+mdtable(pd.DataFrame(js).query("scope=='all_MD'")[['number_group','metric','N','P','E','targets','ratio','CI_low','CI_high']])+'\n\n环节5分钟和PL峰值无有效数据，不提供相应人数形式结果。\n')
dump('06_reproducibility/internal/Game_Analysis_Summary.json',dict(coverage=coverage.to_dict('records'),metadata_hits=None,eligible_rows=int(g.primary_eligible.sum()),all_opposition_rows=len(g),unknown_rows=int(g.number_group.eq('未明确分类').sum()),paired=pairs.to_dict('records')))
print('GAME SUPPORT\n'+coverage.to_string(index=False));print('WITHIN SESSION\n'+pairs[['group_a','group_b','metric','N','P','E','C','estimate','CI_low','CI_high']].to_string(index=False))
