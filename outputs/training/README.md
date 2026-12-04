# GRPO training logs

Per-step training metrics and full trainer configuration for the two GRPO runs logged to
Weights & Biases ([`daksh-jain24-spit/parkinsons-motor-env`](https://wandb.ai/daksh-jain24-spit/parkinsons-motor-env)),
exported from the public WandB API so they're preserved with the code.

| WandB run | Name | Steps | KL (first → last) | Steps with zero reward variance |
|---|---|---:|---|---:|
| `wd9zf4ps` | motorassist-grpo-0426-0711 | 141 | 0.570 → 0.730 | 37% |
| `cpd9njqb` | motorassist-grpo-0426-0811 ("Run 2" in `docs/RESULTS.md`) | 270 | 0.654 → 0.770 | 70% |

Files per run:

- `<run>_history.csv`: one row per optimizer step, all `train/*` metrics logged by TRL's
  `GRPOTrainer` (loss, reward, reward_std, kl, frac_reward_zero_std, learning_rate, …).
- `<run>_config.json`: the full trainer configuration as logged by WandB (`hub_token` is
  masked by the trainer).

Shared hyperparameters (both runs): base model `unsloth/qwen3-4b-unsloth-bnb-4bit`, learning
rate 2e-6 with a linear schedule, `num_generations` 2, `beta` 0.02, temperature 0.8, max
completion length 128, seed 3407, loss type `bnpo`.

Notes:

- `../output_table.txt` is the console log of `cpd9njqb`: its first step matches exactly.
- `../reward.csv` (67 steps, KL starting at 0.413) matches **neither** WandB run. Its source is
  still to be identified.
- "Zero reward variance" means `frac_reward_zero_std = 1`: every completion in each GRPO group
  got the same reward, so that step has no policy-gradient signal. See the related issue.
