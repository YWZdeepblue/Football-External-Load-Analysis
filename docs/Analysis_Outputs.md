# Manuscript and supplementary output crosswalk

Paths below are relative to the configured output directory. Filenames under the analysis folders are quantitative intermediates. The final Word/Excel layouts and restricted source lineages are maintained separately.

| Manuscript item | Main code and source |
|---|---|
| Figure 1 and Table 1 | `stage35_unify.py` writes the sample hierarchy and matched indexes. The submitted diagram has a manual vector layout. |
| Figure 2 | `stage35_whole_session.py` writes `core/02_whole_session_analysis/All_MD_Whole_Session_Results.csv` and model outputs. `figure_table_english_figures.py` consumes the authorised Figure 2 point and summary tables. |
| Figure 3 and Table 2 | `stage35_change_contrast.py` writes `core/03_change_contrast/Change_Contrast_Summary.csv`, cluster estimates, crossed REML fits and sensitivity outputs. |
| Figure 4 | `stage35_drill_integration.py` produces the whole-session and drill numerical decompositions and `All_MD_Content_Composition.csv` under `core/04_drill_integration/`. |
| Figure 5 and Table 3 | `stage35_match_reference.py` and `stage35_common_reference.py` produce the target-match comparisons, common-measure triplets and complete microcycles under `core/05_match_reference/`. |

| Supplementary items | Principal analysis sources |
|---|---|
| S1–S3 and figures S1–S2 | Whole-session daily profiles, window-specific observations and frozen measure-specific paired summaries. |
| S4–S5 and figure S3 | `stage36_peaks.py` for all-window and direct window contrasts. `stage35_change_contrast.py` for the two primary tests. |
| S6–S11 and figures S4–S5 | Original coded drill classification and naming crosswalk, `stage35_drill_integration.py` for accumulated-load decomposition, and `stage36_games.py` for game-format, within-session or target comparisons. |
| S12–S17 and figure S6 | Frozen official-match aggregates, metric-specific target comparison inputs, and the `stage35_common_reference.py`, `stage35_match_reference.py`, `stage36_peaks.py` and `stage36_games.py` outputs. Common sets and resampling follow the paper's matched target support. |
| S18–S20 | `stage35_change_contrast.py` and `stage36_peaks.py` sensitivity outputs. S19 also uses frozen threshold comparisons. `stage36_reference_sensitivity.py` produces the alternative reference and weighting comparisons. |
| S21 and figure S7 | `stage36_peaks.py` writes `Peak_Availability.csv`. The formal drill coverage block displays the eligible 1- and 3-min running measures. The remaining panels use whole-session comparisons and matched-drill outputs. |
| S22 | `stage35_whole_session.py` and `stage36_peak_models.py` provide statistical model coefficients and diagnostics alongside the frozen benchmark files. |

The supplementary figure runner renders the historical panel order and applies the archived layout edits. Use `english_supplement_figures.py` on the resulting SVG folder for the seven formal English figures. The final report contains figures S1–S7. The older Figure S8 is an internal check. Supplementary Table S8 remains part of the manuscript.
