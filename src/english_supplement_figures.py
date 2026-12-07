"""Apply the archived English labels to the seven submission SVG figures."""
import argparse
import copy
from pathlib import Path
import re

from lxml import etree

CJK = re.compile(r"[\u3400-\u9fff]")

AXES = {
 '比赛相对日':'Match-relative day',
 '跑动峰值（m/min）':'Peak running rate (m/min)',
 'PL峰值（AU/min）':'Peak PL rate (AU/min)',
 '峰值与累计量相对变化差（百分点）':'Difference in relative change (percentage points)',
 '累计TD与跑动峰值':'Accumulated TD and peak running rate',
 '累计PL与PL峰值':'Accumulated PL and peak PL rate',
 '对抗训练人数规模（人/队）':'Players per team',
 '参与时间（min）':'Duration (min)',
 '累计TD（m）':'Accumulated TD (m)',
 '平均HSR速率（m/min）':'Mean HSR rate (m/min)',
 '平均跑动速率（m/min）':'Mean running rate (m/min)',
 '平均跑动速率':'Mean running rate',
 'A 参与时长':'A  Participation duration',
 'B 累计TD':'B  Accumulated TD',
 'C 平均HSR速率':'C  Mean HSR rate',
 'D 平均跑动速率':'D  Mean running rate',
 'E 1分钟跑动峰值':'E  1-min peak running rate',
 'F 3分钟跑动峰值':'F  3-min peak running rate',
 '训练/比赛（%）':'Training / match (%)',
 '微周期':'Microcycle',
 '训练日或完整观测微周期':'Training day or completely observed microcycle',
 '训练/比赛峰值（%）':'Training / match peak (%)',
 '跑动峰值':'Peak running rate',
 'PL峰值':'Peak PL rate',
 '全部赛季中整课':'All in-season',
 '环节活动内整课':'Drill sessions',
 '整课与环节匹配样本':'Drill-matched',
 '整课同窗峰值（m/min）':'Whole-session peak (m/min)',
 '训练环节最高峰值（m/min）':'Highest observed drill peak (m/min)',
 '1分钟跑动峰值（N=1604）':'1-min peak running rate (N = 1604)',
 '3分钟跑动峰值（N=754）':'3-min peak running rate (N = 754)',
}
for w in (1,3,5):
    AXES[f'{w}分钟']=f'{w} min'
    AXES[f'{w}分钟跑动峰值']=f'{w}-min peak running rate'
    AXES[f'{w}分钟PL峰值']=f'{w}-min peak PL rate'
    AXES[f'{w}分钟跑动峰值（m/min）']=f'{w}-min peak running rate (m/min)'
for pair in ('1–4','5–8','9–11'):
    AXES[pair.replace('–','—')+'人/队']=pair

def nontext(root):
    clone=copy.deepcopy(root)
    for t in clone.xpath('//*[local-name()="text"]'):
        t.getparent().remove(t)
    return etree.tostring(clone,method='c14n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    source = args.input.resolve(strict=True)
    dest = args.output.resolve()
    if dest == source or dest == repo or repo in dest.parents:
        parser.error("Choose a separate output directory outside the repository")
    dest.mkdir(parents=True, exist_ok=True)
    for number in range(1, 8):
        name = f"Figure_S{number}.svg"
        doc = etree.parse(str(source / name))
        root = doc.getroot()
        before = nontext(root)
        for label in root.xpath('//*[local-name()="text"]'):
            value = label.text or ""
            if CJK.search(value):
                label.text = AXES[value]
            label.set("style", label.get("style", "").replace("'Microsoft YaHei'", "'Times New Roman'"))
        assert nontext(root) == before
        doc.write(str(dest / name), encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
