from stage36_common import *
rr=read('05_match_reference/Common_Multidimensional_Reference_Records.csv');old=read('05_match_reference/Common_Multidimensional_Reference_Summary.csv');out=[]
for (level,k),g in rr.groupby(['level','metric']):
    s=old[old.level.eq(level)&old.metric.eq(k)].iloc[0]
    target=g.groupby('target_event_id').ratio.mean().mean();player=g.groupby('player_id').ratio.mean().mean()
    assert np.isclose(target,s.ratio,atol=1e-10)
    out.append(dict(level=level,metric=k,N=len(g),P=g.player_id.nunique(),targets=g.target_event_id.nunique(),target_equal_ratio=target,player_equal_ratio=player,player_minus_target_pp=player-target,record_equal_ratio=g.ratio.mean(),median=g.ratio.median(),q25=g.ratio.quantile(.25),q75=g.ratio.quantile(.75),CI_low=s.CI_low,CI_high=s.CI_high,CI_method='继承正文目标聚类5000次条件区间；CI仅对应目标等权估计'))
save('03_supplementary/tables/Common_Reference_Weight_Sensitivity.csv',pd.DataFrame(out))
print('SAME-COHORT WEIGHT SENSITIVITY',len(out),'rows')
