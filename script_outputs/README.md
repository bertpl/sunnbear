# script_outputs

The scripts in `scripts/` and the benchmark suite pipeline (`python -m sunnbear._core.benchmark.suites.pipeline`) write their output files here, each into its own subfolder. Most take that subfolder on the command line, for example `--inspection-dir script_outputs/regeneration` or `--workspace script_outputs/pipeline`; `scripts/pre_check_formulas.py` always writes to `script_outputs/pre_check`.

Git ignores everything in this folder except this README.
