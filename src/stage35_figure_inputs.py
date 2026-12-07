from stage35_common import *
s=read('03_change_contrast/Change_Contrast_Summary.csv');r=read('03_change_contrast/Change_Contrast_Records.csv');di=data('analysis_records').set_index('record_id')
for frame in [s,r]:
 frame['peak_window_minutes']=3;frame['peak_raw_md3']=3*frame.peak_md3;frame['peak_raw_md1']=3*frame.peak_md1;frame['peak_raw_metric']=frame.peak_metric.str.replace('_rate','',regex=False)
for label,g in r.groupby('contrast'):
 raw=g.peak_raw_metric.iloc[0];assert np.allclose(g.peak_raw_md3,g.record_id_md3.map(di[raw]),atol=1e-8) and np.allclose(g.peak_raw_md1,g.record_id_md1.map(di[raw]),atol=1e-8)
save('03_change_contrast/Change_Contrast_Summary.csv',s);save('03_change_contrast/Change_Contrast_Records.csv',r)
support=read('01_unified_data/Sample_Hierarchy_Check.csv');ref=read('05_match_reference/Common_Multidimensional_Reference_Summary.csv');ts=[]
ts.append(dict(number=1,title='各研究层级的实际样本',headers=['分析层级','记录或配对N','球员P','活动或目标数','区间数'],rows=[[z.sample,str(z.N),str(z.players),str(z.events_or_targets),str(z.intervals)] for z in support.itertuples()],note='整课、环节、配对及目标记录为不同观测单位。季中原始环节覆盖124/126课；严格B覆盖84课，C为两课均严格的配对交集。',widths=[165,85,60,100,65]))
rows=[]
names={'TD_peak3':'累计TD与3分钟跑动峰值','PL_peak3':'累计PL与3分钟PL峰值','TD_rate_peak3':'TD/min与3分钟跑动峰值','PL_rate_peak3':'PL/min与3分钟PL峰值'}
for z in s.itertuples():
 unit='m' if z.total_metric=='td' else 'AU' if z.total_metric=='pl' else 'm/min' if z.total_metric=='td_per_min' else 'AU/min';pu='m' if 'TD' in z.contrast else 'AU';pru=pu+'/min'
 rows.append([names[z.contrast],f'{int(z.N)}/{int(z.P)}/{int(z.C)}',f'{z.total_md3:.2f}→{z.total_md1:.2f}\n({unit})',f'{z.peak_raw_md3:.2f}→{z.peak_raw_md1:.2f} ({pu})\n{z.peak_md3:.2f}→{z.peak_md1:.2f} ({pru})',f'{z.total_change:.2f}%\n{z.peak_change:.2f}%'])
ts.append(dict(number=2,title='完全共同配对中的原量与相对变化',headers=['指标对','N/P/C','第一指标\nMD−3→MD−1','3分钟峰值\nMD−3→MD−1','第一指标变化\n峰值变化'],rows=rows,note='先逐人同区间计算100×(MD−1/MD−3−1)，再区间内及区间间等权。第一项累计量或平均速率与峰值来自完全相同的记录。峰值同时给出3分钟窗口原量及速率；D及其推断见图3和S15。',widths=[110,60,95,140,70]))
rows=[]
for k,name in [('td','累计TD'),('td_per_min','平均TD/min'),('mii3_distance_rate','3分钟跑动峰值'),('mii3_pl_rate','3分钟PL峰值')]:
 row=[name]
 for level in ['triad_md3','triad_md1','microcycle']:
  z=ref[ref.metric.eq(k)&ref.level.eq(level)].iloc[0];row.append(f'{z.ratio:.2f}\n[{z.CI_low:.2f}, {z.CI_high:.2f}]')
 rows.append(row)
ts.append(dict(number=3,title='共同指标集合中整课及完整观测微周期的实际比赛相对暴露',headers=['指标','MD−3 (%)','MD−1 (%)','5—8天微周期 (%)'],rows=rows,note='单课四指标共同三联89条、21人、11目标；微周期共同59条、18人、8目标。先个人训练/实际比赛比例，再目标内球员和目标间等权；括号为目标聚类5000次Bootstrap的条件95%区间。原97三联各指标全样本及原区间估计完整保留S6，其他参照敏感性亦保留。',widths=[130,115,115,115]))
dump('logs/main_tables.json',ts)
for t in ts:save('07_main_figures_tables/tables/Table'+str(t['number'])+'.csv',pd.DataFrame(t['rows'],columns=t['headers']))
groups={'对抗与比赛形式':'对抗与比赛形式','战术与定位球':'战术与定位球','热身与激活':'热身与激活'}
def groupcat(c):return groups.get(c,'其他已标注类别')
comp=read('04_drill_integration/All_MD_Content_Composition.csv');comp['display_group']=comp.category.map(groupcat);save('07_main_figures_tables/figure_data/MD_Content_Display.csv',comp)
dec=read('04_drill_integration/Exact_Distance_Decomposition_Summary.csv');dec=dec[dec.scope.eq('C_common_TD_peak')&dec.metric.eq('td')].copy();dec['display_group']=dec.category.map(groupcat);dc=dec.groupby('display_group')[['delta','duration_component','rate_component','appearance_component']].sum().reset_index();save('07_main_figures_tables/figure_data/Content_Decomposition_Display.csv',dc)
j=read('05_match_reference/Whole_Drill_Actual_Target_Summary.csv');j['display_group']=j.category.map(groupcat);save('07_main_figures_tables/figure_data/Joint_Target_Display.csv',j)
f=[dict(number=1,title='研究层级与三个研究模块的连接',caption='整课训练构成研究基础，变化幅度检验使用同人同区间共同配对；严格分段及其实际目标连接用于内容构成分析。活动、球员整课、环节和目标记录分别计数。'),dict(number=2,title='赛前不同训练日的整课负荷组织',caption='小点为独立训练活动内球员均值，菱形为活动等权均值；未将球员记录当独立课。MD−5至−1用于主要组织背景，MD−6、MD及长间隔MD−8PLUS完整描述见S2和SF21。PL与峰值按各自有效集合，完整N见S2。'),dict(number=3,title='累计量或平均速率与3分钟峰值的配对变化差',caption='D为峰值百分比变化减第一指标百分比变化，正值表示第一指标下降更多。实点与实线为等区间估计及球员/区间双向聚类95%区间；空心点与虚线为交叉REML模型估计及Wald区间，各自权重和假设不同。上两项为主要检验，下两项为补充，完整样本及Holm校正见S15。'),dict(number=4,title='不同训练日的内容组成及共同配对的累计量构成',caption='A为B中各MD的活动等权时长份额，B为HSR份额，零分母排除且各日有效N见S14；这些日别描述不视为同人比较。C为同一107组共同TD—峰值配对、29人、6区间的TD精确分解；持续参与者拆时长及速率，类别出现或退出单列。其他仅为显示合并，原始14类和所有名称保留；原表舍入差另列，不强制归一化。'),dict(number=5,title='同人同课下整课及关键训练类别的实际比赛相对暴露',caption='A为严格且能连实际目标的整课TD及各类别贡献，类别比例相加与整课仅有原报告显示精度差。B为实际参与对抗类别且双方有效的同人同课TD/min，C为该类别3分钟峰值；每个面板独立使用其真正共同集合，N及目标数Q逐日标注。点为目标内球员等权后目标等权，100%是实际比赛参照，不作为训练达标阈值。没有有效类别或窗口的日子留空，不填0。')]
for x in f:x.update(png=f'07_main_figures_tables/Figure{x["number"]}.png',pdf=f'07_main_figures_tables/Figure{x["number"]}.pdf',svg=f'07_main_figures_tables/Figure{x["number"]}.svg')
dump('logs/figure_catalog.json',f)
archive_code(__file__);print('Prepared',len(ts),'main tables and',len(f),'main figures')
