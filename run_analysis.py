"""Run the archived football external-load analyses on authorised inputs."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

CORE = (
    "stage35_unify", "stage35_change_contrast", "stage35_whole_session",
    "stage35_drill_integration", "stage35_match_reference",
    "stage35_statistical_reports", "stage35_common_reference", "stage35_figure_inputs",
)
SUPPLEMENT = ("stage36_peaks", "stage36_peak_models", "stage36_games", "stage36_reference_sensitivity")
FIGURES = ("stage36_figures", "supp40_figures", "figure_table_english_figures")


def launch(config_path, mode, run_step, repository):
    config_path = Path(config_path).resolve(strict=True)
    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    repo = Path(repository).resolve()

    def get_path(key, must_exist=False):
        path = (config_path.parent / config[key]).resolve(strict=must_exist)
        if path == repo or repo in path.parents:
            raise ValueError(f"{key} must be outside the release directory")
        return path

    output = get_path("output")
    input_paths = {
        "SMF_BASELINE_ROOT": get_path("baseline", True),
        "SMF_DRILL_ROOT": get_path("drill_audit", True),
        "SMF_FROZEN_INPUT": get_path("frozen_tables", True),
    }
    if mode == "figures":
        input_paths["STAGE36_FIGURE_INPUTS"] = get_path("figure_inputs", True)
        input_paths["SMF_MAIN_FIGURE_INPUTS"] = get_path("main_figure_inputs", True)
        input_paths["SMF_FIGURE2_INPUTS"] = get_path("figure2_inputs", True)
    if any(path == output or path in output.parents or output in path.parents for path in input_paths.values()):
        raise ValueError("Output and input paths must be separate")
    input_paths["SMF_CORE_OUTPUT"] = output / "core"
    input_paths["SMF_SUPPLEMENT_OUTPUT"] = output / "supplement"
    env = dict(os.environ, **{key: str(value) for key, value in input_paths.items()})
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["MPLCONFIGDIR"] = str(output / "matplotlib_cache")
    output.mkdir(parents=True, exist_ok=True)
    (output / "logs").mkdir(exist_ok=True)
    steps = {"core": CORE, "supplement": SUPPLEMENT, "all": CORE + SUPPLEMENT, "figures": FIGURES}[mode]
    if mode in {"supplement", "all"}:
        (output / "supplement/03_supplementary/tables").mkdir(parents=True, exist_ok=True)
    for step in steps:
        log = output / "logs" / (step + ".txt")
        print(f"Running {step}", flush=True)
        with log.open("w", encoding="utf-8") as file:
            run_step(step, env, file)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--mode", choices=("core", "supplement", "all", "figures"), default="all")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent

    def run_step(step, env, log):
        subprocess.run([sys.executable, str(root / "src" / (step + ".py"))], env=env, stdout=log,
                       stderr=subprocess.STDOUT, check=True)

    launch(args.config, args.mode, run_step, root)


if __name__ == "__main__":
    main()
