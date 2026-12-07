# Football external load analysis

Analysis code for a longitudinal study of accumulated and peak external loads in professional football. The analyses describe changes from match day minus three (MD−3) to match day minus one (MD−1), the contribution of training activities to distance, and training loads relative to each player's next officially scheduled match with eligible observations.

## Installation

Use Python 3.11 in a dedicated environment. The versions in `requirements.txt` match the verified analysis and plotting environment. The figure scripts use Arial and Microsoft YaHei where available, with Times New Roman for the English supplementary SVG labels. Font substitutions may change the visual rendering.

```sh
python -m pip install -r requirements.txt
python run_analysis.py --help
```

## Input and execution

Copy `config.example.json` to a private folder and set the paths to the authorised inputs and a separate output directory. All paths are relative to the configuration file unless absolute. The runner keeps inputs and outputs outside this repository. Use the original filenames and fields listed in [Input CSV headers](docs/Input_Headers.md). Keep shared player, session, interval and match keys consistent across files and retain every official match in the calendar used to assign match-relative days.

```sh
python run_analysis.py --config ../private_config.json --mode all
python run_analysis.py --config ../private_config.json --mode figures
python src/english_supplement_figures.py --input ../private_analysis_output/supplement/submission_figures/Supplementary_Figures --output ../private_analysis_output/supplement/english_supplement
```

The first command runs `core` then `supplement`. These modes can also be run separately in that order. The second command uses separately authorised plotting tables. The third command applies English labels to supplementary figures S1–S7. The historical figure workflow also produces internal quality-control material. Handle all files generated with real inputs as restricted pending review.

Run the following example with no study inputs to exercise workbook selection, metric validity, model fitting, clustered inference, bootstrapping and plotting. The example generates its own artificial data. Its results illustrate execution only.

```sh
python examples/synthetic_smoke.py --output ../synthetic_run
```

## Data access and citation

Individual GPS records, vendor reports, player and activity linkage data, original training labels and record-level outputs are subject to participant confidentiality and club authorisation. Contact the study's corresponding author about authorised data access and provide the analytical scope of your request.

Cite this software using [CITATION.cff](CITATION.cff) together with the exact commit used. Cite the article separately when formal bibliographic details are available. A distribution licence is pending confirmation by the code rights holders.
