from stage36_common import *

# Anonymous plot inputs preserve values and grouping but contain no identifying source paths or dates.
INPUT = Path(os.environ.get('STAGE36_FIGURE_INPUTS', Path(__file__).resolve().parents[1] / 'figure_inputs'))
_LOOKUP = json.loads((INPUT / 'Input_Lookup.json').read_text(encoding='utf-8'))
def read(key): return pd.read_csv(INPUT / _LOOKUP[key], low_memory=False)
def frozen(key):
    if key != 'analysis_records': raise KeyError(key)
    return pd.read_csv(INPUT / 'Whole_Peak_Source_Values.csv', low_memory=False)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import MaxNLocator
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':14,'axes.titlesize':14,'axes.labelsize':14,'xtick.labelsize':12,'ytick.labelsize':12,'legend.fontsize':12,'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False,'pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white'})
colors=['#246A89','#D18A3C','#78966F','#A4A6AD'];groups=['对抗与比赛形式','战术与定位球','热身与激活','其他已标注类别'];days=['MD-4','MD-3','MD-2','MD-1'];catalog=[]
def finish(f,ident,title,caption,supp=False):
    folder='03_supplementary/Supplementary_Figures' if supp else '02_figures_tables'
    for ext in ['png','pdf','svg']:f.savefig(O/folder/(ident+'.'+ext),dpi=320,bbox_inches='tight',metadata={'Creator':'Research figures'} if ext=='pdf' else None)
    plt.close(f);catalog.append(dict(id=ident,title=title,caption=caption,folder=folder,png=f'{folder}/{ident}.png',svg=f'{folder}/{ident}.svg',pdf=f'{folder}/{ident}.pdf'))
def grid(ax):ax.grid(axis='y',alpha=.17);ax.set_axisbelow(True)
def mdlabels(dd):return [s.replace('-','−').replace('8PLUS','8+') for s in dd]
def box(ax,x,y,w,h,s,fill='#F1F4F6'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.01',facecolor=fill,edgecolor='#8797A3'));ax.text(x+w/2,y+h/2,s,ha='center',va='center',fontsize=13)

f,ax=plt.subplots(figsize=(10,5.6));ax.axis('off');ax.set(xlim=(0,1),ylim=(0,1))
box(ax,.02,.73,.29,.23,'整课训练基础\n全季158课／3119条\n季中126课／2466条')
box(ax,.36,.73,.28,.23,'已观测正式比赛\n14场／145条有效记录\n源Duration≥45min／21人')
box(ax,.69,.73,.29,.23,'实际目标比赛参照\n97组三联／12目标\n59微周期／8目标')
box(ax,.03,.35,.44,.25,'累计量—3分钟峰值共同配对\nTD 270组／31人／17区间\nPL 173组／29人／11区间','#E7F0F5')
box(ax,.54,.35,.43,.25,'真实训练内容\n严格84课／1610条整课／5711环节\n共同107配对／29人／6区间','#EEF3E9')
box(ax,.13,.02,.74,.21,'同人同课整课—关键类别—实际目标\n436条／20人／52活动／12目标\n累计量、平均速率与同窗峰值分别解释','#F7F1E7')
for a,b in [((.16,.73),(.24,.60)),((.50,.73),(.74,.60)),((.83,.73),(.83,.60)),((.25,.35),(.35,.23)),((.75,.35),(.65,.23))]:ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':'#536B78','lw':1.6})
finish(f,'Figure1','研究样本层级与三个研究模块','活动、球员整课、训练环节、配对及球员—目标比赛分别计数。正式比赛共150条源整课记录，145条达到Duration≥45min；各GPS指标另按有效性筛选。原97组三联和59微周期保留，正文跨维度展示使用共同89组三联和共同59微周期。')

tr=read('01_unified_data/Inseason_Whole_Sessions.csv');mdays=['MD-5',*days];plots=[('td','A 累计TD','m'),('hsr','B 累计HSR','m'),('td_per_min','C 平均跑动速率','m/min'),('pl_per_min','D 平均PL速率','AU/min'),('mii3_distance_rate','E 3分钟跑动峰值','m/min'),('mii3_pl_rate','F 3分钟PL峰值','AU/min')]
f,axs=plt.subplots(2,3,figsize=(10.8,6.9));rng=np.random.default_rng(SEED);units={}
for ax,(k,title,unit) in zip(axs.flat,plots):
    vals=[];means=[];E=[]
    for i,day in enumerate(mdays):
        z=tr[tr.md_label.eq(day)].groupby('event_id')[k].mean().dropna();ax.scatter(i+rng.uniform(-.10,.10,len(z)),z,s=21,color=colors[0],alpha=.38,edgecolors='none');means.append(z.mean());E.append(len(z));vals.extend(z)
    ax.plot(range(5),means,'D-',color='#163E57',ms=5,lw=1.7);ax.set_title(title,loc='left');ax.set_xticks(range(5),mdlabels(mdays));ax.set(xlabel='比赛相对日',ylabel=unit);ax.text(.02,.98,'E='+','.join(map(str,E)),transform=ax.transAxes,fontsize=10,va='top');grid(ax);units.setdefault(k if unit=='m' else unit,[]).append((ax,max(vals)))
for unit,ls in units.items():
    lim=max(x[1] for x in ls)*1.12
    for ax,_ in ls:ax.set_ylim(0,lim);ax.yaxis.set_major_locator(MaxNLocator(5))
f.subplots_adjust(left=.08,right=.99,top=.94,bottom=.10,wspace=.41,hspace=.51)
finish(f,'Figure2','赛前不同训练日的多维整课负荷组织','小点为活动内球员均值，菱形及连线为活动等权均值；E为各日有效训练活动数。各指标使用各自有效集合，同单位的速率面板统一尺度。全MD样本量、记录与活动离散程度及其他指标见补充表；图中不作独立记录显著性推断。')

s=read('03_change_contrast/Change_Contrast_Summary.csv');m=read('03_change_contrast/Crossed_REML_Diagnostics.csv');f,ax=plt.subplots(figsize=(10.2,5.5));names=['累计TD 与 3分钟跑动峰值','累计PL 与 3分钟PL峰值','TD/min 与 3分钟跑动峰值','PL/min 与 3分钟PL峰值']
for j,z in enumerate(s.itertuples()):
    y=3-j;cc=colors[0] if j<2 else '#7C838B';ax.errorbar(z.D,y+.09,xerr=[[z.D-z.CI_low],[z.CI_high-z.D]],fmt='o',color=cc,capsize=4,lw=2);mm=m[m.contrast.eq(z.contrast)&m.stable].iloc[0];ax.errorbar(mm.estimate,y-.14,xerr=[[mm.estimate-mm.Wald_low],[mm.Wald_high-mm.estimate]],fmt='D',mfc='white',color=colors[1],capsize=3,lw=1.3,ls='--');ax.text(35.6,y,f'{z.D:.2f}\n[{z.CI_low:.2f}, {z.CI_high:.2f}]',fontsize=11,va='center')
ax.set_yticks(range(4),[names[3-j]+f'\nN/P/C={int(s.iloc[3-j].N)}/{int(s.iloc[3-j].P)}/{int(s.iloc[3-j].C)}' for j in range(4)]);ax.axvline(0,color='gray',ls=':');ax.set(xlim=(-7,49),ylim=(-.6,3.6),xlabel='峰值相对变化 − 第一指标相对变化（百分点）');ax.grid(axis='x',alpha=.16);ax.plot([],[],color=colors[0],marker='o',label='双向聚类');ax.plot([],[],color=colors[1],marker='D',mfc='white',ls='--',label='交叉REML');ax.legend(loc='upper center',bbox_to_anchor=(.45,1.13),ncol=2,frameon=False);f.subplots_adjust(left=.36,right=.99,bottom=.17,top=.88)
finish(f,'Figure3','累计量或平均速率与3分钟峰值的共同配对变化差','D为峰值相对变化减第一指标相对变化，单位为百分点。实点及95%CI采用球员/区间双向CR1聚类和有限簇t参考；空心点及Wald95%CI为交叉随机截距模型，点与区间按各自模型成套展示。上两项为正文主要检验，主要P值作两项Holm校正；下两项为辅助比较。N为共同配对、P为球员、C为独立比赛间区间。')

comp=read('07_main_figures_tables/figure_data/MD_Content_Display.csv');dc=read('07_main_figures_tables/figure_data/Content_Decomposition_Display.csv');whole=read('04_drill_integration/Whole_TD_Time_Rate_Decomposition.csv').groupby('interval_id')[['TD_duration_component','TD_rate_component','TD_delta']].mean().mean()
f=plt.figure(figsize=(10.8,9.0));gs=f.add_gridspec(3,6,height_ratios=[1, .70, 1.05]);axs=[f.add_subplot(gs[0,i*2:(i+1)*2]) for i in range(3)]
for ax,k,title,unit in zip(axs,['minutes','td_share','hsr_share'],['A 类别参与时长','B TD贡献','C HSR贡献'],['min','%','%']):
    bottom=np.zeros(4)
    for cat,cc in zip(groups,colors):
        vals=np.array([comp.loc[comp.md_label.eq(day)&comp.display_group.eq(cat),k].sum() for day in days]);ax.bar(range(4),vals,bottom=bottom,color=cc,width=.58,label=cat);bottom+=vals
    ax.set_xticks(range(4),mdlabels(days));ax.set(ylabel=unit,xlabel='比赛相对日');ax.set_title(title,loc='left');ax.set_ylim(0,110 if k!='minutes' else max(bottom)*1.12);grid(ax)
a=f.add_subplot(gs[1,:]);vals=[whole.TD_duration_component,whole.TD_rate_component,whole.TD_delta];a.barh([2,1,0],vals,color=[colors[0],colors[1],'#394B56'],height=.52);a.set_yticks([2,1,0],['整课时长项','整课速率项','整课实际TD差']);a.set(xlim=(-3000,1000),xlabel='MD−1减MD−3的TD差（m）');a.set_title('D 整课270组共同配对的精确分解',loc='left');a.axvline(0,color='gray',lw=.8)
for y,v in zip([2,1,0],vals):a.text(v-45,y,f'{v:.2f}',ha='right',va='center',fontsize=11)
b=f.add_subplot(gs[2,:]);neg=np.zeros(4);pos=np.zeros(4)
for k,cc,nm in zip(['duration_component','rate_component','appearance_component'],colors[:3],['持续参与者时长项','持续参与者速率项','类别出现或退出项']):
    vals=np.array([dc.loc[dc.display_group.eq(cat),k].sum() for cat in groups]);base=np.where(vals>=0,pos,neg);b.bar(range(4),vals,bottom=base,color=cc,width=.58,label=nm);pos+=np.maximum(vals,0);neg+=np.minimum(vals,0)
b.set_xticks(range(4),['对抗与比赛形式','战术与定位球','热身与激活','其他已标注类别']);b.set(ylabel='类别TD差（m）',xlabel='实际训练类别',ylim=(-3000,1000));b.axhline(0,color='gray',lw=.8);b.set_title('E 严格107组共同配对的类别精确分解',loc='left');b.legend(loc='upper center',bbox_to_anchor=(.5,-.23),ncol=3,frameon=False,fontsize=12);grid(b)
f.legend(*axs[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.53,1.0),ncol=4,frameon=False,fontsize=12);f.subplots_adjust(top=.93,bottom=.13,left=.15,right=.99,hspace=.9,wspace=1.25)
finish(f,'Figure4','真实训练内容构成及累计TD的精确分解','A—C来自严格分段B：活动内球员、活动间等权。MD−4至−1分别为225/358/289/212条、11/19/15/11活动，HSR份额有效N为223/352/256/205。类别缺席仅时长和累计量记结构性0，速率和峰值不填0。份额保留源精度，未强制归一化。D使用270组TD—峰值共同配对；E使用107组严格内容共同配对、29人、6区间，均为区间内球员及区间间等权。持续参与类别按对称公式分解，单日出现另列出现/退出项。D、E为不同集合，组成项不解释为因果效应。')

j=read('07_main_figures_tables/figure_data/Joint_Target_Display.csv');rates=read('05_match_reference/Same_Session_Category_Rate_Comparisons.csv');pk=read('05_match_reference/Same_Session_Category_Peak_Comparisons.csv');f,axs=plt.subplots(1,3,figsize=(10.8,4.8));a,b,c=axs;bottom=np.zeros(4)
for cat,cc in zip(groups,colors):
    vals=np.array([j.loc[j.level.eq('category')&j.metric.eq('td')&j.md_label.eq(day)&j.display_group.eq(cat),'ratio'].sum() for day in days]);a.bar(range(4),vals,bottom=bottom,width=.6,color=cc,label=cat);bottom+=vals
wh=j[j.level.eq('whole')&j.metric.eq('td')].set_index('md_label');a.scatter(range(4),[wh.loc[x,'ratio'] for x in days],marker='D',color='#293C47',s=29,zorder=3);a.set_xticks(range(4),[mdlabels([x])[0]+f'\n{int(wh.loc[x,"N"])}/{int(wh.loc[x,"targets"])}' for x in days]);a.set_title('A 累计TD及类别贡献',loc='left')
for ax,zz,title in [(b,rates[rates.metric.eq('td_per_min')],'B 对抗类别平均速率'),(c,pk[pk.window.eq(3)],'C 对抗类别3分钟峰值')]:
    z=zz[zz.category.eq(groups[0])].set_index('md_label').loc[days];ax.plot(range(4),z.whole_ratio,'o-',color='#394B56',label='同课整课',ms=5);ax.plot(range(4),z.category_ratio,'s--',color=colors[0],label='对抗类别',ms=5);ax.set_xticks(range(4),[mdlabels([x])[0]+f'\n{int(z.loc[x,"N"])}/{int(z.loc[x,"targets"])}' for x in days]);ax.set_title(title,loc='left');ax.legend(loc='lower left',frameon=False,fontsize=11)
for ax in axs:ax.set(ylim=(0,120),ylabel='实际目标比赛（%）',xlabel='比赛相对日\n下行数字为N/Q');ax.set_yticks(np.arange(0,121,20));ax.axhline(100,color='#7C8389',ls=':',lw=1.2);grid(ax)
f.legend(*a.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.52,1.02),ncol=4,frameon=False,fontsize=12);f.subplots_adjust(top=.82,bottom=.28,left=.07,right=.99,wspace=.44)
finish(f,'Figure5','整课及对抗类别相对于同人实际目标比赛的暴露','各面板均先个人训练/实际目标比赛×100，再目标内球员及目标间等权；100%线表示该指标比赛参照。A展示同一整课各类别的累计贡献；B、C限定实际参加对抗类别且整课与类别双方同时有效的同人同课集合。N为球员—课，Q为独立目标比赛数；各面板集合不同，3分钟类别峰值只有1—5个目标，图为描述性点估计，无误差线。')

# Supplementary Figures S1 and S2: time windows share units and axis limits within family.
pm=pd.read_csv(INPUT/'Peak_All_MD.csv');dd=['MD-5',*days]
for sig,ident,unit,title in [('distance','Figure_S1','m/min','不同MD的1、3、5分钟跑动峰值'),('pl','Figure_S2','AU/min','不同MD的1、3、5分钟PL峰值')]:
    f,axs=plt.subplots(1,3,figsize=(10.8,4.3));upper=0
    for ax,w in zip(axs,[1,3,5]):
        z=pm[pm.metric.eq(f'mii{w}_{sig}_rate')].set_index('md_label').loc[dd];yy=z.event_equal_mean;ax.errorbar(range(5),yy,yerr=z.event_SD,fmt='o-',color=colors[0],capsize=3,lw=1.5);upper=max(upper,(yy+z.event_SD).max());ax.set_title(f'{w}分钟窗口',loc='left');ax.set_xticks(range(5),mdlabels(dd));ax.set(xlabel='比赛相对日',ylabel=unit);grid(ax);ax.text(.02,.98,'E='+','.join(z.E.astype(int).astype(str)),transform=ax.transAxes,fontsize=10,va='top')
    for ax in axs:ax.set_ylim(0,upper*1.12)
    f.subplots_adjust(left=.08,right=.99,bottom=.18,top=.88,wspace=.44)
    finish(f,ident,title,'点为活动内球员均值后的活动等权均值，误差线为活动均值的样本标准差，非置信区间。三个窗口采用相同单位及范围；各自有效集合，E标注活动数。全部MD及重复观测模型见补充表，源峰值算法未由连续序列重新计算。',True)

rr=pd.read_csv(INPUT/'Peak_Training_Match.csv');rr=rr[rr.cohort.eq('all_three_windows_common')];f,axs=plt.subplots(1,2,figsize=(10.4,4.6))
for ax,sig,unit in zip(axs,['distance','pl'],['跑动峰值','PL峰值']):
    for w,cc in zip([1,3,5],colors[:3]):
        z=rr[rr.metric.eq(f'mii{w}_{sig}_rate')].set_index('md_label').reindex([*days,'cycle_5to8']);ax.plot(range(5),z.ratio,'o-',color=cc,label=f'{w}分钟',ms=5)
    ax.set_xticks(range(5),[*mdlabels(days),'微周期']);ax.set(ylabel='实际目标比赛（%）',xlabel='训练日或完整观测微周期',ylim=(0,150));ax.set_title(unit,loc='left');ax.axhline(100,color='gray',ls=':');grid(ax);ax.legend(frameon=False,fontsize=12)
f.subplots_adjust(left=.08,right=.99,bottom=.21,top=.88,wspace=.33)
finish(f,'Figure_S3','不同时间窗口训练峰值相对于实际目标比赛','同人同窗比值，目标内球员和目标间等权；每种峰值家族均限定三个窗口共同有效的记录。微周期取完整观测课中的最高有效峰值，各窗口另报每课峰值均完整的敏感性。图为描述性点估计，95%目标聚类条件区间及N/P/Q见对应表。100%不表示训练达标界限。',True)

gm=pd.read_csv(INPUT/'Game_Format_Results.csv');gm=gm[gm.level.eq('number_group')];labels=['每队1—4人','每队5—8人','每队9—11人'];f,axs=plt.subplots(2,3,figsize=(10.8,6.6))
for ax,k,unit,title in zip(axs.flat,['duration_minutes','td','hsr_per_min','td_per_min','mii1_distance_rate','mii3_distance_rate'],['min','m','m/min','m/min','m/min','m/min'],['A 参与时长','B 累计TD','C HSR速率','D TD速率','E 1分钟跑动峰值','F 3分钟跑动峰值']):
    z=gm[gm.metric.eq(k)].set_index('format').reindex(labels);ax.bar(range(3),z.event_equal_mean,color=colors[:3],width=.55);good=z.CI_low.notna();ix=np.where(good)[0]
    if len(ix):ax.errorbar(ix,z.loc[good,'event_equal_mean'],yerr=[z.loc[good,'event_equal_mean']-z.loc[good,'CI_low'],z.loc[good,'CI_high']-z.loc[good,'event_equal_mean']],fmt='none',ecolor='#354651',capsize=3)
    ax.set_xticks(range(3),['1—4人','5—8人','9—11人']);ax.set(xlabel='原名明确的每队人数',ylabel=unit);ax.set_title(title,loc='left');grid(ax);ax.text(.02,.98,'E='+','.join(z.E.fillna(0).astype(int).astype(str)),transform=ax.transAxes,fontsize=10,va='top')
    vals=z.CI_high.fillna(z.event_equal_mean);ax.set_ylim(0,max(vals.max()*1.18,1))
f.subplots_adjust(left=.08,right=.99,top=.93,bottom=.12,hspace=.56,wspace=.41)
finish(f,'Figure_S4','明确人数对抗形式的累计量 速率与峰值','仅对称双方人数明确、无附加角色及复合转换的严格环节。每队1—4/5—8/9—11人为按实际人数设置的操作性分组，未等同场地大小。同球员同课同组先累计时长和距离、取最高有效同窗；活动内球员和活动间等权。误差线为活动聚类5000次条件95%CI，少于3活动不计算，小人数组3分钟峰值无有效记录。组间均值不代表控制任务与MD后的效应。',True)

gm=pd.read_csv(INPUT/'Game_Format_Training_Match.csv');gm=gm[gm.scope.eq('all_MD')];f,axs=plt.subplots(1,3,figsize=(10.8,4.5))
for ax,k,title in zip(axs,['td_per_min','mii1_distance_rate','mii3_distance_rate'],['平均跑动速率','1分钟跑动峰值','3分钟跑动峰值']):
    z=gm[gm.metric.eq(k)].set_index('number_group').reindex(labels);ax.bar(range(3),z.ratio,color=colors[:3],width=.55);good=z.CI_low.notna();ix=np.where(good)[0]
    if len(ix):ax.errorbar(ix,z.loc[good,'ratio'],yerr=[z.loc[good,'ratio']-z.loc[good,'CI_low'],z.loc[good,'CI_high']-z.loc[good,'ratio']],fmt='none',ecolor='#354651',capsize=3)
    ax.set_xticks(range(3),['1—4人','5—8人','9—11人']);ax.set(xlabel='原名明确的每队人数',ylabel='实际目标比赛（%）',ylim=(0,140));ax.set_title(title,loc='left');ax.axhline(100,color='gray',ls=':');grid(ax);ax.text(.02,.98,'Q='+','.join(z.targets.fillna(0).astype(int).astype(str)),transform=ax.transAxes,fontsize=10,va='top')
f.subplots_adjust(left=.08,right=.99,top=.89,bottom=.20,wspace=.43)
finish(f,'Figure_S5','明确人数对抗形式与同人实际目标比赛的对应','个人同窗同单位比值后目标内球员、目标间等权。各人数组及指标使用各自有效集合，误差线为目标聚类5000次条件95%CI；少于3目标不计算区间。Q为独立目标数。小人数组3分钟峰值无有效记录；人数规模与任务、时长及MD未形成充分共同支持，不作规模因果推断。',True)

ps=pd.read_csv(INPUT/'Peak_Window_Paired.csv');ps=ps[ps.cohort.eq('window_specific')];f,axs=plt.subplots(1,2,figsize=(10.5,4.5))
for ax,fam,title in zip(axs,['running','mechanical'],['累计TD与不同窗口跑动峰值','累计PL与不同窗口PL峰值']):
    z=ps[ps.family.eq(fam)].set_index('window').loc[[1,3,5]];ax.errorbar(z.estimate,range(3),xerr=[z.estimate-z.CI_low,z.CI_high-z.estimate],fmt='o',color=colors[0],capsize=4,lw=2);ax.set_yticks(range(3),[f'{w}分钟\nN={int(z.loc[w,"N"])}, C={int(z.loc[w,"C"])}' for w in [1,3,5]]);ax.axvline(0,color='gray',ls=':');ax.set(xlim=(0,36),ylim=(-.5,2.5),xlabel='峰值相对变化 − 累计量相对变化（百分点）');ax.invert_yaxis();ax.set_title(title,loc='left');ax.grid(axis='x',alpha=.17)
f.subplots_adjust(left=.12,right=.99,bottom=.23,top=.85,wspace=.40)
finish(f,'Figure_S6','不同峰值时间窗口的累计量与峰值变化差','各窗口采用其累计量和峰值两日共同有效的配对；点为等区间估计，误差线为球员/区间双向CR1聚类的逐项95%CI。补充六项P值作Holm校正，正文3分钟原两项校正家族保留。另报告三个窗口共同集合、窗口间直接差、交叉REML及留一区间敏感性。',True)

cmp=read('02_whole_session_analysis/A_B_Whole_Session_Comparison.csv');f,axs=plt.subplots(1,3,figsize=(10.8,4.5));alld=['MD-8PLUS','MD-6','MD-5',*days,'MD']
for ax,k,title in zip(axs,['td','td_per_min','mii3_distance_rate'],['累计TD（m）','平均跑动速率（m/min）','3分钟峰值（m/min）']):
    for scope,cc,label in [('A_all',colors[0],'全部整课A'),('A_in_B_events','#8E969D','A限B活动'),('B_strict_drills',colors[1],'严格环节B')]:
        z=cmp[cmp.cohort.eq(scope)&cmp.metric.eq(k)].set_index('md_label').reindex(alld);ax.plot(range(8),z.event_equal_mean,'o-',color=cc,label=label,ms=4)
    ax.set_xticks(range(8),mdlabels(alld),rotation=45,ha='right');ax.set_title(title,loc='left');ax.set_xlabel('比赛相对日');grid(ax)
f.legend(*axs[0].get_legend_handles_labels(),loc='upper center',ncol=3,frameon=False);f.subplots_adjust(left=.07,right=.99,top=.79,bottom=.28,wspace=.35)
finish(f,'Figure_S7','全部整课与严格环节集合的选择比较','活动内球员、活动间等权。全部A、限制于B活动的A及严格B分别展示，用于区分活动选择和课内球员选择；各MD使用各自有效集合。MD−6及MD同日活动较少，仅作背景描述。',True)

q=read('01_unified_data/Strict_Inseason_Drills.csv');di=frozen('analysis_records').set_index('record_id');identity=[]
for w in [1,3]:
    k=f'mii{w}_distance'
    for rid,z in q[q[k+'_valid']].groupby('whole_record_id'):
        identity.append(dict(window=w,whole=di.loc[rid,k]/w,maximum=z[k].max()/w))
idn=pd.DataFrame(identity);f,axs=plt.subplots(1,2,figsize=(10.3,4.5))
for ax,w in zip(axs,[1,3]):
    z=idn[idn.window.eq(w)];ax.scatter(z.whole,z.maximum,s=17,alpha=.3,color=colors[0]);upper=max(z.whole.max(),z.maximum.max())*1.05;ax.plot([0,upper],[0,upper],ls=':',color='gray');ax.set(xlim=(0,upper),ylim=(0,upper),xlabel='整课同窗峰值（m/min）',ylabel='最高已观测环节峰值（m/min）');ax.set_title(f'{w}分钟，N={len(z)}，全部数值相等',loc='left');ax.set_aspect('equal',adjustable='box')
f.subplots_adjust(left=.10,right=.98,top=.88,bottom=.20,wspace=.38)
finish(f,'Figure_S8','最高已观测环节峰值与整课同窗峰值的来源一致性','1分钟1604条、3分钟754条球员—课，最高有效已观测环节值均等于整课同窗值。各具体环节源值并不普遍相同；本核查不构成独立于整课峰值的新统计证据。源字段并列时不强行归属单一类别。',True)
dump('02_figures_tables/Figure_Catalog.json',catalog[:5]);dump('03_supplementary/Supplementary_Figure_Catalog.json',catalog[5:]);write('03_supplementary/Supplementary_Figure_Captions.md','# 补充图图注\n\n'+'\n\n'.join(f'## {x["id"].replace("Figure_","Figure ")} {x["title"]}\n\n{x["caption"]}' for x in catalog[5:])+'\n')
print('FIGURES',len(catalog),'native SVG + PDF + PNG; no source identities or dates')
