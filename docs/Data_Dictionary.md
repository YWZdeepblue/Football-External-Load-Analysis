# Data dictionary

The manuscript pipeline starts from the original quality-controlled analytical tables. Use UTF-8 CSV with a header row, period decimal separators and empty cells for unavailable numeric values. Record keys are strings. Dates used to assign official match-relative days use ISO 8601. Use `True` and `False` for eligibility flags. These fields and data types should agree across tables. See [Input CSV headers](Input_Headers.md) for the complete headers.

| Input | Unit and purpose |
|---|---|
| `analysis_records.csv` | One qualified player–activity record. `record_id` is unique. `player_id`, `event_id`, `interval_id`, `event_date`, `md_label`, `month`, `position_code`, `event_type` and `competition` determine linkage, eligibility and model design. |
| `observed_interval_registry.csv` | Player–interval records and the next scheduled, official `target_event_id`. Preserve fixtures with unavailable GPS for calendar calculations. |
| `md3_md1_pair_keys.csv`, `paired_records.csv` | Existing within-player and within-interval MD−3 and MD−1 links. The latter holds per-metric paired values. Use consistent `record_id_md3` and `record_id_md1`. |
| `triad_keys_ge45.csv`, `triad_metric_records.csv` | Eligible training–training–target match keys and per-metric values. The target is the scheduled fixture, with observed GPS for the same player. Apply the original positive-denominator condition. |
| `microcycle_metric_records.csv` | One player–microcycle–metric entry. `complete_observed`, `gap_class`, `target_competition`, `target_minutes`, `exposure` and `target_value` govern analysis inclusion. The primary set uses completely observed 5–8-day intervals. |
| `md_model_contrasts.csv`, `md_model_diagnostics.csv` | Historical benchmark coefficients and diagnostics for a consistency check during the core model rerun. |
| `Qualified_Training_Drills.csv`, `All_Original_Named_Drills.csv` | Coded player–drill records, including parent `whole_record_id`, original labels used for classification, `drill_category`, `duration_minutes` and the original peak validity flags. Place these under `drill_audit/02_full_season_drill_data/`. |
| `126_Training_Event_Coverage.csv`, `Target_Match_Drill_Connection.csv` | Source coverage and link audit. Place these in `drill_audit/03_coverage_and_qc/` and `drill_audit/04_microcycle_connection/`. |
| Figure inputs | The supplementary renderer uses `Input_Lookup.json` plus the specific analytical CSVs it maps to. The main English renderer uses the approved main plotting inputs and the separate Figure 2 point/summary tables. |

## Metrics and missingness

- `td`, `hsr`, and `sprint` are accumulated GPS distances in metres. HSR uses >19.8 km/h and includes sprinting above 25.2 km/h. `pl` is accumulated PlayerLoad in arbitrary units.
- `td_per_min`, `hsr_per_min`, `sprint_per_min`, `pl_per_min` use GPS-recorded net duration, in metres or arbitrary units per minute. `vmax` is in km/h.
- `mii1_distance`, `mii3_distance`, `mii5_distance` and their `pl` equivalents hold the vendor-reported peak window totals. The `_rate` columns divide the corresponding total by its window duration. Use the historical `_valid` flags for eligible drill windows. The interval is not reconstructed from GPS coordinates.
- Structural absence of a training category is distinct from unavailable measurement, zero observed load and failure to match a target fixture.
- Source-path, sheet or row fields are historical provenance columns. Restricted fields and real identity mappings stay outside the release directory. Report-only audit paths can use opaque local labels if the approved data keep the original analytical keys and values.

## Preparing an authorised export

The preparation helper `read_selected_cells(workbook_path, selection)` expects four fields in the selection table. `record_id` is a coded record key, `metric` is the canonical field name, `sheet` is the source worksheet name and `cell` is its A1 address. Create the selection locally after reconciling overlapping or repeated report views. Select one numeric source per record and metric and retain the approved activity or drill level.

`quality_control_whole(records)` takes `duration_minutes` and the whole-activity source totals. It retains raw values in `raw_*`, applies the recorded PL, speed and nested-window checks, and derives rates. `qualify_drill_peaks(drills, whole)` uses `whole_record_id` and an already selected whole-activity export. A drill peak must have sufficient duration and pass the same-window upper-bound check. Running peaks also have the drill distance ceiling. These functions do not select the strict cohort. The frozen drill files carry the separately reviewed reporting scope, content category and completeness flags used by the manuscript pipeline.
