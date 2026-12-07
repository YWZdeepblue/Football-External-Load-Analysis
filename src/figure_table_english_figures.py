"""Render English labels on the frozen Figure 1–5 analysis inputs."""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.text import Text
import numpy as np
import pandas as pd
from PIL import Image
import pymupdf

import os
OUTPUT = Path(os.environ['SMF_SUPPLEMENT_OUTPUT']) / 'english_figures'
FROZEN = Path(os.environ['SMF_MAIN_FIGURE_INPUTS'])
F2 = Path(os.environ['SMF_FIGURE2_INPUTS'])
COLORS = ['#24465C', '#64869A', '#AEC0CA', '#798186']
NAVY, BLUE, LIGHT, GRAY = COLORS
INK, GRID, REF = '#25343D', '#E5E9EC', '#596269'
CATEGORIES = ['对抗与比赛形式', '战术与定位球', '热身与激活', '其他已标注类别']
EN_CATEGORIES = ['Competitive and game-based drills', 'Tactical and set-piece exercises', 'Warm-up and activation activities', 'Other training drills']
HATCH = ['', '//', '...', 'xx']
DAYS = ['MD-4', 'MD-3', 'MD-2', 'MD-1']
plt.rcParams.update({'font.family':'Arial','font.size':12.5,'axes.labelsize':12,'xtick.labelsize':11.6,'ytick.labelsize':11.6,'legend.fontsize':11.7,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':REF,'axes.labelcolor':INK,'text.color':INK,'xtick.color':REF,'ytick.color':REF,'axes.linewidth':.85,'pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white'})


def frame(name, source=FROZEN):
    return pd.read_csv(source / name, low_memory=False)


def grid(ax, axis='y'):
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=GRID, lw=.72)


def panel(ax, letter, title, size=13.1, pad=10):
    ax.set_title(f'{letter}  {title}', loc='left', pad=pad, fontweight='bold', fontsize=size)


def xticks(ax, days=DAYS, details=None):
    labels = [d.replace('-', '−') for d in days]
    if details is not None:
        labels = [f'{day}\n{n}/{q}' for day, (n, q) in zip(labels, details)]
    ax.set_xticks(range(len(days)), labels)


def legend(fig, handles, y, columns, **kw):
    return fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(.51,y), ncol=columns, frameon=False, columnspacing=1.35, handlelength=2.0, **kw)


def categories(fig, y):
    return legend(fig,[Patch(facecolor=c, edgecolor='white', hatch=h, label=n) for c,h,n in zip(COLORS,HATCH,EN_CATEGORIES)],y,2)


def save(fig, num):
    path = OUTPUT / 'Figures' / f'Figure{num}_English'
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for item in fig.findobj(match=Text):
        if item.get_visible() and item.get_text():
            assert not any('\u3400' <= c <= '\u9fff' for c in item.get_text()), item.get_text()
    for extension in ('.png','.svg','.pdf'):
        fig.savefig(path.with_suffix(extension),dpi=600,metadata={'Title':f'Figure {num}'} if extension != '.png' else None)
    plt.close(fig)
    with Image.open(path.with_suffix('.png')) as png:
        assert all(abs(d-600)<.05 for d in png.info['dpi'])
    with pymupdf.open(path.with_suffix('.pdf')) as pdf:
        assert len(pdf)==1 and not any('\u3400' <= c <= '\u9fff' for c in pdf[0].get_text())


def figure1():
    fig=plt.figure(figsize=(10.8,6.3));ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    def box(x,y,w,h,title,body,emphasis=False,body_size=13.0):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.004,rounding_size=.008',facecolor='#F2F6F8' if emphasis else 'white',edgecolor=BLUE,lw=1.05))
        ax.text(x+.016,y+h-.037,title,color=NAVY,fontsize=15,fontweight='bold',va='top')
        ax.text(x+.016,y+h-.091,body,fontsize=body_size,va='top',linespacing=1.32)
    def arrow(xy):
        ax.annotate('',xy=xy[1],xytext=xy[0],arrowprops=dict(arrowstyle='-|>',color=REF,lw=1.1,shrinkA=0,shrinkB=0))
    box(.024,.751,.626,.221,'Full-season training records','34 players · 158 sessions · 3119 player-session observations\nIn-season: 31 players · 126 sessions · 2466 observations')
    box(.678,.751,.298,.221,'Observed official matches','14 matches · 150 player-match records\nGPS duration ≥45 min:\n145 records · 21 players',body_size=11.9)
    box(.024,.388,.442,.277,'Whole-session analyses','Match-relative-day profiles and models\nTD: 270 pairs · 31 players · 17 intervals\nPL: 173 pairs · 29 players · 11 intervals',True)
    box(.492,.388,.484,.277,'Recorded training drills','Raw coverage: 124 of 126 in-season sessions\nStrict sample: 84 sessions · 1610 player-session\nobservations · 5711 player-drill observations\n107 pairs · 29 players · 6 intervals',True)
    box(.024,.035,.952,.265,'Within-player linkage to actual target matches','97 matched triplets; 89 jointly valid triplets · 21 players · 11 target matches\n59 completely observed microcycles · 18 players · 8 target matches\n436 whole-session–drill category–match links · 20 players · 52 sessions · 12 target matches',True)
    for link in [((.243,.75),(.243,.67)),((.592,.75),(.592,.67)),((.246,.384),(.246,.305)),((.752,.384),(.752,.305))]:arrow(link)
    # Route the match records around the drill panel to the common reference analysis.
    ax.plot([.969,.989,.989],[.751,.713,.215],color=REF,lw=1.1,solid_joinstyle='round')
    arrow(((.989,.215),(.98,.215)))
    save(fig,1)


def figure2():
    points=frame('Final_Activity_Points.csv',F2);means=frame('Final_Plot_Values.csv',F2)
    assert (len(points),len(means))==(509,30)
    data=frame('Whole_Session_Plot_Records.csv');days=['MD-5',*DAYS]
    titles=['Total distance (TD)','Average running rate','3-min peak running rate','High-speed running distance','Average Player Load rate','3-min peak Player Load rate']
    fig,axes=plt.subplots(2,3,figsize=(11.1,6.7));fig.subplots_adjust(left=.078,right=.982,bottom=.127,top=.817,wspace=.33,hspace=.55)
    for ax,metric,name,letter,unit in zip(axes.flat,means.metric.unique(),titles,'abcdef',['m','m/min','m/min','m','AU/min','AU/min']):
        vals=means[means.metric.eq(metric)].set_index('md_label').loc[days];m=vals.iloc[0]
        pts=points[points.metric.eq(metric)]
        ax.scatter(pts.x,pts.value,s=23,color=BLUE,alpha=.27,edgecolors='none',zorder=2)
        for day,row in vals.iterrows():
            verify=data[data.md_label.eq(day)].groupby('event_id')[metric].mean().dropna().sort_index()
            saved=pts[pts.md_label.eq(day)].set_index('event_id').value.sort_index()
            assert verify.index.equals(saved.index) and np.allclose(verify,saved) and len(verify)==row.E and np.isclose(verify.mean(),row['mean'])
        ax.plot(range(5),vals['mean'],'o-',color=NAVY,lw=2,ms=6,mec='white',mew=.55,zorder=3)
        for x,(_,row) in enumerate(vals.iterrows()):
            label=f'{row["mean"]:.0f}' if unit=='m' else f'{row["mean"]:.1f}'
            assert float(label)==row.label
            ax.annotate(label,(x,row['mean']),xytext=(0,7),textcoords='offset points',ha='center',color=NAVY,fontsize=12,fontweight='bold',bbox=dict(facecolor='white',edgecolor='none',alpha=.92,pad=.3),zorder=4)
        ax.set_title(f'{letter}  {name}',loc='left',pad=25,fontweight='bold',fontsize=13.8)
        ax.text(.0,1.026,'E = '+', '.join(vals.E.astype(str)),transform=ax.transAxes,color=REF,fontsize=11,va='bottom')
        xticks(ax,days);ax.set(xlim=(-.43,4.43),ylim=(m.axis_low,m.axis_high),ylabel=unit)
        ax.set_yticks(np.arange(m.axis_low,m.axis_high+.01,m.tick_step));grid(ax)
        assert pts.value.between(m.axis_low,m.axis_high).all()
    legend(fig,[Line2D([],[],marker='o',linestyle='',color=BLUE,alpha=.43,label='Mean across players within each session'),Line2D([],[],marker='o',color=NAVY,lw=2,label='Equal-weight mean across sessions')],.984,2)
    fig.supxlabel('Match-relative day',y=.032,fontsize=13)
    save(fig,2)


def figure3():
    s=frame('Core_Change_Contrasts.csv');reml=frame('Core_Crossed_REML.csv')
    assert s[['D','CI_low','CI_high']].round(2).values.tolist()==[[22.41,16.88,27.95],[23.46,18.48,28.45],[7.79,.29,15.28],[7.23,-1.73,16.19]]
    assert s[['N','P','C']].values.tolist()==[[270,31,17],[173,29,11],[270,31,17],[173,29,11]]
    assert s.loc[s.role.eq('primary'),'P_Holm_two_primary'].lt(.001).all()
    fig=plt.figure(figsize=(11,4.88));ax=fig.add_axes([.329,.20,.456,.62]);num=fig.add_axes([.81,.20,.183,.62]);num.axis('off')
    names=['Accumulated TD vs 3-min peak running rate','Accumulated PL vs 3-min peak PL rate','TD/min vs 3-min peak running rate','PL/min vs 3-min peak PL rate']
    for j,z in enumerate(s.itertuples()):
        y=3-j;cc=NAVY if j<2 else GRAY;m=reml[reml.contrast.eq(z.contrast)&reml.stable].iloc[0]
        ax.errorbar(z.D,y+.10,xerr=[[z.D-z.CI_low],[z.CI_high-z.D]],fmt='o',color=cc,lw=2,capsize=4,ms=6)
        ax.errorbar(m.estimate,y-.13,xerr=[[m.estimate-m.Wald_low],[m.Wald_high-m.estimate]],fmt='D',mfc='white',color=BLUE,lw=1.3,capsize=3,ms=5)
        val=f'{z.D:.2f} [{z.CI_low:.2f}, {z.CI_high:.2f}]'.replace('-','−')
        num.text(.0,y,val+ ('\nHolm-adjusted P < 0.001' if j<2 else '\nSecondary comparison'),fontsize=13,va='center',color=cc,linespacing=1.3)
    ax.set_yticks([3,2,1,0],[n+f'\nN/P/C = {z.N}/{z.P}/{z.C}' for n,z in zip(names,s.itertuples())],fontsize=11.8);ax.tick_params(axis='y',length=0,pad=9)
    ax.set(xlim=(-7,34),ylim=(-.55,3.55),xlabel='Peak relative change minus comparator change (percentage points)');ax.set_xticks([0,10,20,30]);ax.axvline(0,color=REF,ls='--',lw=1);grid(ax,'x');ax.axhline(1.5,color=GRID,lw=1)
    num.set(ylim=ax.get_ylim(),xlim=(0,1));num.text(.0,3.73,'D [95% CI]',fontweight='bold',fontsize=13)
    legend(fig,[Line2D([],[],color=NAVY,marker='o',lw=1.6,label='Two-way CR1 estimate and 95% CI'),Line2D([],[],color=BLUE,marker='D',mfc='white',lw=1.3,label='Crossed REML estimate and 95% Wald CI')],.968,2)
    save(fig,3)


def figure4():
    comp=frame('Content_MD_Display.csv');dec=frame('Content_Decomposition_Display.csv').set_index('display_group').loc[CATEGORIES];whole=frame('Whole_Decomposition_Plot_Records.csv').groupby('interval_id')[['TD_duration_component','TD_rate_component','TD_delta']].mean().mean()
    assert np.isclose(dec.delta,dec.duration_component+dec.rate_component+dec.appearance_component).all()
    assert whole.round(2).tolist()==[-972.71,-919.07,-1891.78]
    assert dec.iloc[0].round(2).tolist()==[-2527.30,-1456.68,44.66,-1115.28]
    fig=plt.figure(figsize=(11.4,8.0));boxes=[[.075,.575,.25,.263],[.398,.575,.25,.263],[.718,.575,.25,.263]]
    for pos,k,t,u,lab in zip(boxes,['minutes','td_share','hsr_share'],['Participation duration','Contribution to accumulated TD','Contribution to HSR'],['min','%','%'],'abc'):
        ax=fig.add_axes(pos);bottom=np.zeros(4)
        for cat,cc,h in zip(CATEGORIES,COLORS,HATCH):
            values=np.array([comp.loc[comp.md_label.eq(d)&comp.display_group.eq(cat),k].sum() for d in DAYS]);ax.bar(range(4),values,bottom=bottom,color=cc,hatch=h,width=.59,edgecolor='white',lw=.5,clip_on=False)
            if k!='minutes':
                for x,v,b in zip(range(4),values,bottom):
                    if v>=16:ax.text(x,b+v/2,f'{v:.1f}',ha='center',va='center',fontsize=11.5,color='white' if cc==NAVY else INK,bbox=dict(facecolor=cc,edgecolor='none',pad=.16))
            bottom+=values
        # Small independent rounding differences can leave stack tops slightly above the 100% tick.
        assert np.max(bottom)<(90 if k=='minutes' else 103)
        panel(ax,lab,t);xticks(ax);ax.set(ylabel=u,ylim=(0,90 if k=='minutes' else 100));ax.set_yticks([0,30,60,90] if k=='minutes' else [0,25,50,75,100]);grid(ax)
    categories(fig,.988)
    a=fig.add_axes([.197,.162,.268,.284]);b=fig.add_axes([.698,.162,.272,.284]);
    for ax,t,l in [(a,'Whole-session TD decomposition','d'),(b,'Drill-category TD decomposition','e')]:
        panel(ax,l,t,size=13.0,pad=25);ax.set(xlim=(-3100,1400));ax.set_xticks([-3000,-2000,-1000,0,1000]);ax.axvline(0,color=REF,lw=.9);grid(ax,'x')
    a.text(0,1.022,'270 within-player pairs',transform=a.transAxes,fontsize=11,va='bottom');b.text(0,1.022,'107 within-player pairs',transform=b.transAxes,fontsize=11,va='bottom')
    a.barh([2,1,0],whole,color=[NAVY,BLUE,INK],height=.46);a.set(ylim=(-.6,2.6));a.set_yticks([2,1,0],['Duration component','Running-rate component','Total change'])
    for y,v in zip([2,1,0],whole):a.annotate(f'{v:.2f}'.replace('-','−'),(v,y),xytext=(-5,0),textcoords='offset points',ha='right',va='center',fontsize=11)
    neg=np.zeros(4);pos=np.zeros(4)
    for key,color,h in [('duration_component',NAVY,''),('rate_component',BLUE,'//'),('appearance_component',LIGHT,'..')]:
        values=dec[key].to_numpy();base=np.where(values>=0,pos,neg);b.barh(range(4),values,left=base,color=color,edgecolor='white',linewidth=.6,height=.52,hatch=h)
        v=values[0];x=base[0]
        if abs(v)>=120:b.text(x+v/2,0,f'{v:+.2f}'.replace('-','−'),ha='center',va='center',fontsize=11,color='white' if color==NAVY else INK,bbox=dict(facecolor=color,edgecolor='none',pad=.20))
        elif abs(v)>.01:b.annotate(f'{v:+.2f}',(x+v,0),xytext=(5,0),textcoords='offset points',va='center',fontsize=11)
        neg+=np.minimum(values,0);pos+=np.maximum(values,0)
    b.scatter(dec.delta,range(4),marker='D',s=26,color=INK,zorder=5)
    short=['Competitive and game-based drills','Tactical and set-piece exercises','Warm-up and activation activities','Other training drills']
    b.set_yticks(range(4),[f'{n}\nTotal {v:+.2f}'.replace('Total -','Total −') for n,v in zip(short,dec.delta)],fontsize=10.9);b.set_ylim(3.6,-.60)
    a.tick_params(axis='y',length=0);b.tick_params(axis='y',length=0,pad=6)
    fig.text(.584,.089,'Change in TD from MD−3 to MD−1 (m)',ha='center',fontsize=12.5)
    legend(fig,[Patch(facecolor=NAVY,label='Duration component'),Patch(facecolor=BLUE,hatch='//',edgecolor='white',label='Running-rate component'),Patch(facecolor=LIGHT,hatch='..',edgecolor='white',label='Category appearance/disappearance'),Line2D([],[],marker='D',color=INK,ls='',label='Category total')],.058,4,fontsize=10.8)
    save(fig,4)


def figure5():
    joint=frame('Joint_Target_Display.csv');rates=frame('Shared_Category_Rates.csv');peak=frame('Shared_Category_Peaks.csv')
    fig,axes=plt.subplots(1,3,figsize=(11.1,4.65),sharey=True);fig.subplots_adjust(left=.095,right=.988,top=.670,bottom=.245,wspace=.23)
    a,b,c=axes;bottom=np.zeros(4)
    for cat,col,h in zip(CATEGORIES,COLORS,HATCH):
        vals=np.array([joint.loc[joint.level.eq('category')&joint.metric.eq('td')&joint.md_label.eq(d)&joint.display_group.eq(cat),'ratio'].sum() for d in DAYS]);a.bar(range(4),vals,bottom=bottom,width=.56,color=col,hatch=h,edgecolor='white',lw=.45);bottom+=vals
    wh=joint[joint.level.eq('whole')&joint.metric.eq('td')].set_index('md_label').loc[DAYS];a.scatter(range(4),wh.ratio,marker='D',color=INK,s=35,zorder=4);xticks(a,details=zip(wh.N,wh.targets));panel(a,'a','Accumulated TD')
    for ax,z,t,lab in [(b,rates[rates.metric.eq('td_per_min')],'Average running rate','b'),(c,peak[peak.window.eq(3)],'3-min peak running rate','c')]:
        z=z[z.category.eq(CATEGORIES[0])].set_index('md_label').loc[DAYS];ax.plot(range(4),z.whole_ratio,'o-',color=GRAY,mfc='white',lw=1.85,ms=6);ax.plot(range(4),z.category_ratio,'s--',color=NAVY,lw=1.85,ms=5.2);xticks(ax,details=zip(z.N,z.targets));panel(ax,lab,t)
    for ax in axes:
        ax.set(ylim=(0,120),xlim=(-.48,3.48));ax.set_yticks(np.arange(0,121,20));ax.axhline(100,color=REF,ls=(0,(3,3)),lw=.95);grid(ax)
    a.set_ylabel('Actual target-match value (%)')
    categories(fig,.995)
    legend(fig,[Line2D([],[],marker='D',color=INK,ls='',label='Whole-session total (a)'),Line2D([],[],color=GRAY,marker='o',mfc='white',label='Whole session (b, c)'),Line2D([],[],color=NAVY,marker='s',ls='--',label='Competitive and game-based drills (b, c)')],.821,3,fontsize=11.1)
    fig.supxlabel('Match-relative day (N/Q below each day)',y=.065,fontsize=12.8)
    save(fig,5)


if __name__=='__main__':
    (OUTPUT/'Figures').mkdir(parents=True,exist_ok=True)
    for fn in (figure1,figure2,figure3,figure4,figure5):
        fn()
