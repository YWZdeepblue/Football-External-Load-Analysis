from pathlib import Path
import hashlib
import json
import os
import re

O = Path(os.environ['SMF_SUPPLEMENT_OUTPUT']) / 'submission_figures'
O.mkdir(parents=True, exist_ok=True)
I = O / 'internal'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

from lxml import etree
F=O/'Supplementary_Figures';F.mkdir(exist_ok=True)
S=Path(os.environ['SMF_SUPPLEMENT_OUTPUT'])/'03_supplementary/Supplementary_Figures'
changes=[];qa=[]
for n in range(1,9):
 p=S/f'Figure_S{n}.svg';tree=etree.parse(str(p));old=etree.parse(str(p))
 def settext(node,new):
  if node.text!=new:changes.append({'figure':n,'old':node.text,'new':new});node.text=new
 for a in tree.xpath('//*[local-name()="g" and starts-with(@id,"axes_")]'):
  ai=int(a.get('id').split('_')[-1]);ts=a.xpath('.//*[local-name()="text"]')
  for node in ts:
   text=node.text or '';new=text
   if n in [1,2]:
    fam='跑动' if n==1 else 'PL';u='m/min' if n==1 else 'AU/min'
    if text==u:new=f'{fam}峰值（{u}）'
    if text.endswith('分钟窗口'):new=text.replace('分钟窗口',f'分钟{fam}峰值')
   if n in [3,5] and text=='实际目标比赛（%）':new='训练/比赛峰值（%）' if n==3 else '训练/比赛（%）'
   if n in [4,5]:
    if text=='原名明确的每队人数':new='对抗训练人数规模（人/队）'
    if text in ['1—4人','5—8人','9—11人']:new=text+'/队'
   if n==4:
    units=['参与时间（min）','累计TD（m）','平均HSR速率（m/min）','平均跑动速率（m/min）','1分钟跑动峰值（m/min）','3分钟跑动峰值（m/min）']
    if text in ['min','m','m/min']:new=units[ai-1]
    new={'C HSR速率':'C 平均HSR速率','D TD速率':'D 平均跑动速率'}.get(new,new)
   if n==6:
    new={'峰值相对变化 − 累计量相对变化（百分点）':'峰值与累计量相对变化差（百分点）','累计TD与不同窗口跑动峰值':'累计TD与跑动峰值','累计PL与不同窗口PL峰值':'累计PL与PL峰值'}.get(text,new)
   if n==7:new={'3分钟峰值（m/min）':'3分钟跑动峰值（m/min）'}.get(text,new)
   if n==8:
    if text=='最高已观测环节峰值（m/min）':new='训练环节最高峰值（m/min）'
    if '全部数值相等' in text:new=f'{1 if ai==1 else 3}分钟跑动峰值（N={1604 if ai==1 else 754}）'
   settext(node,new)
   if n in [4,5] and text=='原名明确的每队人数':node.set('style',node.get('style').replace('14px','12px'))
 if n==7:
  for node in tree.xpath('//*[local-name()="g" and @id="legend_1"]//*[local-name()="text"]'):
   new={'全部整课A':'全部赛季中整课','A限B活动':'环节活动内整课','严格环节B':'整课与环节匹配样本'}.get(node.text,node.text);settext(node,new);node.set('style',re.sub(r'font-size: [0-9.]+px','font-size: 10.5px',node.get('style')))
 # Strip all text containers for a strict data-geometry comparison.
 def geometry(t):
  import copy
  root=copy.deepcopy(t.getroot())
  for node in root.xpath('//*[local-name()="g" and starts-with(@id,"text_")]'):node.getparent().remove(node)
  for node in root.xpath('//*[local-name()="metadata"]'):node.getparent().remove(node)
  return etree.tostring(root,method='c14n')
 assert geometry(old)==geometry(tree),n
 # Extra canvas whitespace avoids clipping longer labels without changing plot geometry.
 root=tree.getroot();x,y,w,h=map(float,root.get('viewBox').split());root.set('viewBox',f'{x-12} {y-4} {w+24} {h+8}');root.set('width',f'{w+24}pt');root.set('height',f'{h+8}pt')
 newn={3:6,6:3}.get(n,n)
 out=F/f'Figure_S{newn}.svg';tree.write(str(out),encoding='utf-8',xml_declaration=True)
 qa.append({'figure':newn,'source_figure':n,'all_nontext_elements_identical':True,'canvas_padding_only':[12,4],'source':str(p),'original_sha256':sha(p),'revised_sha256':sha(out)})
dump(I/'Figure_Text_Changes.json',changes);dump(I/'Figure_Geometry_Checks.json',qa)
print('8 SVG figures revised; all data paths, points, bars, error bars and axis coordinates exactly unchanged;',len(changes),'text edits')
