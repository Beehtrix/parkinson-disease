# Figures

Each figure, the code that produces it, and the data behind it. Regenerating a figure
overwrites it; commit the result together with any change to its data.

## `benchmark/`: zero-shot LLM baselines

Produced by `python scripts/plot_model_benchmark.py` (needs `--extra analysis`) from
`outputs/benchmark/summary.json`.

| Figure | Shows |
|---|---|
| `10_score_by_model_task.png` | Mean score per model and task, with success thresholds |
| `11_reward_curves_per_task.png` | Per-step reward over an episode |
| `12_pass_rate_heatmap.png` | Pass rate per model and task |
| `13_biomarker_comparison.png` | Mean beta, tremor and force per model |
| `14_amplitude_traces.png` | Stimulation amplitude over an episode |
| `15_overall_ranking.png` | Overall mean score per model |
| `16_side_effect_load.png` | Side-effect load per model and task |
| `17_score_distribution.png` | Score distribution across seeds |

> **⚠️ These figures include entries without a backing run:** Qwen2.5-72B on medium and hard,
> and all Mistral-7B entries ([#60](https://github.com/VirusHacks/parkinson-disease/issues/60)).
> The script lists them when run, and `--strict` refuses to plot them.

## `trained_vs_baseline.png`

Produced by `python scripts/plot_trained_vs_baseline.py`. **The trained-model scores in it
are projections**: the script's defaults, not measured results (#60).

## Training curves: `00`–`09` and `training_curves.png`

`00_grpo_training_overview.png` … `09_combined_dashboard.png` and `training_curves.png`
show GRPO training metrics (loss, reward, KL, reward variance, run comparison). **No script in
this repository produces them**; they were made during the original training runs. The
underlying per-step logs are committed in [`outputs/training/`](../outputs/training/README.md),
so the figures can be rebuilt from them. Training-run details are being reconciled in
[#58](https://github.com/VirusHacks/parkinson-disease/issues/58).
