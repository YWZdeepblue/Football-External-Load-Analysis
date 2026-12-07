"""Read mapped monitoring cells and apply the archived TD, PL and peak validity rules."""
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils.cell import coordinate_from_string

WINDOWS = (1, 3, 5)
PEAKS = tuple(f"mii{window}_{signal}" for signal in ("distance", "pl") for window in WINDOWS)
METRICS = ("td", "hsr", "sprint", "vmax", "pl", *PEAKS)


def read_selected_cells(workbook_path: Path, selection: pd.DataFrame) -> pd.DataFrame:
    """Extract numeric source cells listed in an authorised, locally prepared selection."""
    required = ["record_id", "metric", "sheet", "cell"]
    selection = selection[required].copy()
    if selection.duplicated(["record_id", "metric"]).any():
        raise ValueError("Provide one reviewed source cell per record and metric")
    for cell in selection.cell:
        coordinate_from_string(cell)
    book = load_workbook(workbook_path, read_only=False, data_only=True)
    try:
        selection["value"] = [
            book[sheet][cell].value for sheet, cell in zip(selection.sheet, selection.cell)
        ]
    finally:
        book.close()
    selection["value"] = pd.to_numeric(selection.value, errors="coerce")
    return selection.pivot(index="record_id", columns="metric", values="value").reset_index()


def quality_control_whole(records: pd.DataFrame) -> pd.DataFrame:
    """Apply the original selected whole-activity metric rules and derive rates."""
    out = records.copy()
    for name in METRICS:
        out[name] = pd.to_numeric(out[name], errors="coerce")
        out[f"raw_{name}"] = out[name]
        out.loc[out[name].lt(0),name] = float("nan")
    out.loc[out.td.gt(0) & out.pl.eq(0),"pl"] = float("nan")
    out.loc[out.vmax.gt(40) | out.vmax.le(0),"vmax"] = float("nan")
    for window in WINDOWS:
        name = f"mii{window}_pl"
        invalid = (out[name].le(0) & out.td.gt(0)) | (out[name].gt(out.pl) & out.pl.gt(0))
        out.loc[invalid,name] = float("nan")
    for signal in ("distance", "pl"):
        decreasing = (out[f"mii1_{signal}"].gt(out[f"mii3_{signal}"]) |
                      out[f"mii3_{signal}"].gt(out[f"mii5_{signal}"]))
        for window in WINDOWS:
            out.loc[decreasing,f"mii{window}_{signal}"] = float("nan")
    duration = out.duration_minutes.where(out.duration_minutes.gt(0))
    for name in ("td", "hsr", "sprint", "pl"):
        out[f"{name}_per_min"] = out[name] / duration
        out[f"raw_{name}_per_min"] = out[f"raw_{name}"] / duration
    for name in PEAKS:
        window = int(name[3])
        out[f"{name}_rate"] = out[name] / window
        out[f"raw_{name}_rate"] = out[f"raw_{name}"] / window
    return out


def qualify_drill_peaks(drills: pd.DataFrame, whole: pd.DataFrame) -> pd.DataFrame:
    """Apply the original row-level containment checks to already matched records."""
    out = drills.copy()
    whole = whole.set_index("record_id", verify_integrity=True)
    key = out.whole_record_id
    metrics = ["td", "hsr", "sprint"]
    contains = (key.isin(whole.index) & out.duration_minutes.gt(0) &
                out[metrics].notna().all(axis=1) & out[metrics].ge(0).all(axis=1) &
                out.hsr.le(out.td) & out.sprint.le(out.hsr))
    for name in metrics:
        contains &= ~out[name].gt(key.map(whole[name])+1)
    contains &= ~out.duration_minutes.gt(key.map(whole.duration_minutes)+1/60)
    out["contained_valid"] = contains
    for name in PEAKS:
        window=int(name[3])
        valid = (contains & out[name].notna() & out.duration_minutes.ge(window) &
                 out[name].ge(0) & out[name].le(key.map(whole[name])+1e-8))
        if name.endswith("_distance"):
            valid &= out[name].le(out.td+1)
        out[f"{name}_valid"] = valid
    return out
