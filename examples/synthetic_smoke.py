"""Exercise the archived pairing model and rendering with entirely artificial data."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from openpyxl import Workbook

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/"src"))
from prepare_monitoring import PEAKS, qualify_drill_peaks, quality_control_whole, read_selected_cells


def fixture_input(folder):
    workbook = Workbook()
    sheet = workbook.active
    sheet["A1"] = 4800
    sheet["A2"] = 170
    path = folder/"explicitly_synthetic.xlsx"
    workbook.save(path)
    selection = pd.DataFrame(
        [("SIM_ONE","td",sheet.title,"A1"),("SIM_ONE","mii1_distance",sheet.title,"A2")],
        columns=["record_id","metric","sheet","cell"],
    )
    observed = read_selected_cells(path,selection).iloc[0]
    assert (observed.td,observed.mii1_distance)==(4800,170)
    record = {"record_id":"SIM_ONE","duration_minutes":60,"td":4800,
              "hsr":200,"sprint":50,"vmax":26,"pl":0}
    record.update(dict(zip(PEAKS,[170,420,620,15,39,57])))
    whole=quality_control_whole(pd.DataFrame([record]))
    assert pd.isna(whole.at[0,"pl"]) and whole.at[0,"mii3_pl_rate"]==13
    drill={**record,"whole_record_id":"SIM_ONE","duration_minutes":2,"td":220}
    drill.update(dict(zip(PEAKS,[155,180,190,12,15,16])))
    drill["hsr"]=25
    drill["sprint"]=5
    checked=qualify_drill_peaks(pd.DataFrame([drill]),whole)
    assert checked.at[0,"mii1_distance_valid"] and not checked.at[0,"mii3_distance_valid"]


def paired_input(frozen, core):
    rng = np.random.default_rng(68421)
    sessions, pairing, paired = [], [], []
    metrics=["td","pl","td_per_min","pl_per_min","mii3_distance_rate","mii3_pl_rate"]
    for block in range(7):
        for player in range(12):
            pid=f"SIM_PLAYER_{player:02d}"
            interval=f"SIM_INTERVAL_{block:02d}"
            row={"player_id":pid,"interval_id":interval}
            data={}
            effect_player=(player-5.5)*0.009
            effect_block=(block-3)*0.013
            for day in ("md3","md1"):
                base=f"{interval}_{pid}_{day}"
                row[f"record_id_{day}"]=base
                duration=float(rng.uniform(48,71) if day=="md3" else rng.uniform(38,61))
                td_rate=float(rng.uniform(72,91))
                pl_rate=float(rng.uniform(7,11))
                offset=(effect_player+effect_block) if day=="md1" else 0
                values=dict(td=duration*td_rate*(1+offset),pl=duration*pl_rate*(1+offset),
                            td_per_min=td_rate*(1+offset),pl_per_min=pl_rate*(1+offset),
                            mii3_distance_rate=float(rng.uniform(114,151))*(1-offset),
                            mii3_pl_rate=float(rng.uniform(14,19))*(1-offset))
                sessions.append(dict(record_id=base,event_id=f"{interval}_{day}",duration_minutes=duration,
                                     raw_pl=values["pl"],**values))
                data[day]=values
            pairing.append(row)
            for key in metrics:
                paired.append(dict(row,metric=key,md3=data["md3"][key],md1=data["md1"][key]))
    pd.DataFrame(sessions).to_csv(frozen/"analysis_records.csv",index=False)
    pd.DataFrame(paired).to_csv(frozen/"paired_records.csv",index=False)
    pd.DataFrame(pairing[::2]).to_csv(core/"01_unified_data/Strict_Drill_Pair_Keys.csv",index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    output=args.output.resolve()
    if output==REPO or REPO in output.parents:
        parser.error("Use a synthetic output folder outside the repository")
    output.mkdir(parents=True,exist_ok=True)
    frozen=output/"frozen"
    core=output/"core"
    frozen.mkdir(exist_ok=True)
    (core/"01_unified_data").mkdir(parents=True,exist_ok=True)
    fixture_input(output)
    paired_input(frozen,core)
    env=dict(os.environ,SMF_CORE_OUTPUT=str(core),SMF_FROZEN_INPUT=str(frozen),
             SMF_BASELINE_ROOT=str(frozen),SMF_DRILL_ROOT=str(frozen),PYTHONDONTWRITEBYTECODE="1")
    runner=os.environ.get("SMF_SMOKE_STEP_RUNNER")
    step=Path(os.environ.get("SMF_SMOKE_PAIRED_SCRIPT",str(REPO/"src/stage35_change_contrast.py")))
    command=[sys.executable,*([runner] if runner else []),str(step)]
    with (output/"synthetic_model.log").open("w",encoding="utf8") as log:
        subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    summary=pd.read_csv(core/"03_change_contrast/Change_Contrast_Summary.csv")
    assert len(summary)==4 and summary.N.eq(84).all() and np.isfinite(summary.SE).sum()>=2
    fitted=pd.read_csv(core/"03_change_contrast/Crossed_REML_Diagnostics.csv")
    assert len(fitted)>0 and fitted.estimate.notna().all()
    with np.load(core/"10_reproducibility/change_contrast_bootstrap_indices.npz") as bootstrap:
        assert len(bootstrap.files)==4 and all(bootstrap[k].shape==(5000,7) for k in bootstrap.files)
    chart,axis=plt.subplots(figsize=(7,3))
    axis.errorbar(summary.D,summary.contrast,
                  xerr=[summary.D-summary.CI_low,summary.CI_high-summary.D],fmt="o")
    axis.set(xlabel="Difference in relative change (percentage points)",title="Artificial smoke-test data")
    chart.savefig(output/"synthetic_contrasts.png",bbox_inches="tight")
    plt.close(chart)
    print("Artificial data: 84 pairs per contrast, four estimates, model output, bootstrap and figure generated.")


if __name__=="__main__":
    main()
