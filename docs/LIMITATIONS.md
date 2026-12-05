# Limitations and threats to validity

MotorAssistEnv is a research simulator. This page lists what it does **not** establish, so results
obtained with it are interpreted correctly. It's kept up to date as issues are resolved; open
items link to their tracking issues.

## 1. What the simulation models

- **One source simulation.** The dynamics are anchored to a single run of the Fleming et al. (2023)
  motor-network model. The environment's 100 steps follow the 100 motor-symptom samples between
  t = 10.02 s and 12.00 s of that run ([data provenance](../parkinsons_Motor/fleming-model-based-brain/README.md)).
  Every task and patient profile is a transformation of that one trajectory, not an independent
  patient.
- **Not fitted to patient data.** Nothing in the environment is calibrated against clinical
  recordings. Agreement with the source *simulation* is tested
  (`tests/test_calibration_validation.py`); agreement with *patients* is not.
- **Partly hand-specified dynamics.** The DBS entrainment surface (amplitude × pulse width) comes
  from the Fleming parameter sweep. Other effects are hand-specified approximations informed by
  the literature, not by the source model:
  - the effect of stimulation **frequency** (`_freq_beta_factor`, `_freq_side_effect_factor`)
  - side-effect accumulation, tachyphylaxis and adaptation
  - medication (L-DOPA) phase
  - stochastic clinical events
  - patient-profile scalings
- **Patient profiles are scalings.** The four profiles (balanced, responsive, fragile, refractory)
  change severity, response, sensitivity and the amplitude ceiling by fixed factors. For example,
  the `responsive` profile receives up to 5% more than the task's documented amplitude cap
  ([#53](https://github.com/VirusHacks/parkinson-disease/issues/53)).
- **Time scale.** One step is a 20 ms window and episodes last 36–150 steps (0.7–3 s of simulated
  time). Effects that develop over minutes to months, such as clinical titration, plasticity and
  disease progression, are outside the model.
- **Downsampled traces.** Force and sEMG traces were downsampled ×100 after simulation; other
  signals are used at their original rate.

## 2. What the scores measure

- **Hand-designed graders.** Episode scores are weighted composites of nine components (force,
  beta, tremor, tracking, safety, smoothness, terminal stability, recovery, and efficiency scaled by
  therapeutic engagement) with hard-failure gates ([REWARD_DESIGN.md](./REWARD_DESIGN.md)). The weights and success thresholds
  are design choices. A different, equally defensible weighting would rank policies differently.
- **Few seeds.** The scripted-baseline benchmark uses 4 public seeds. 95% confidence intervals are
  reported, but they're wide, and many policy differences aren't statistically distinguishable
  ([#52](https://github.com/VirusHacks/parkinson-disease/issues/52)).
- **Tuned baselines.** The `safety_aware` baseline was tuned by policy search against an earlier
  version of the environment and no longer passes `easy` in the current one. The `reference`
  baseline is an **oracle**: it reads the source model's own controller output, which agents
  never see (`tests/test_no_privileged_leak.py`).
- **Reward hacking.** Known exploits are blocked and audited, but a learned policy may still find
  behaviours that score well without being clinically sensible. Scores should be read together
  with the trajectories, not instead of them.

## 3. Status of reported LLM results

- **Unbacked numbers.** Several published numbers aren't backed by committed runs: the trained
  model's scores (projections), Qwen2.5-72B on medium/hard, and all Mistral-7B scores. They're
  marked † in the docs ([#60](https://github.com/VirusHacks/parkinson-disease/issues/60)).
- **Weak GRPO learning signal.** In the main GRPO run, 70% of steps had zero within-group reward
  variance (group size 2), so those steps carried no learning signal. The KL increase is
  therefore not, by itself, evidence of reward-driven learning
  ([#55](https://github.com/VirusHacks/parkinson-disease/issues/55)).
- **Inconsistent training logs.** Training-run provenance has open inconsistencies: one committed
  log matches neither tracked run, and the documented schedule differs from the logged one
  ([#58](https://github.com/VirusHacks/parkinson-disease/issues/58)).
- **Hard was never evaluated.** The training notebook's evaluation cell played hard for 30 of its
  150 steps. Episodes are graded only when they end, so that evaluation could only report 0.0
  for hard, whatever the model did ([#213](https://github.com/VirusHacks/parkinson-disease/issues/213)). The reported hard score can't have come
  from it.
- **What the released adapter was trained on.** The adapter's WandB logs record the replay
  reward of `training/replay_grpo.py`. On that path the training prompts are states from
  heuristic rollouts, by default only the **first 20 steps** of each episode
  (`max_steps_per_episode`), and the reward is the environment's **one-step reward**, not the
  episode grader. The value used for the logged runs isn't recorded. The committed notebook
  trains differently, with multi-turn rollouts and hard capped at 30 steps, so it doesn't
  reproduce the logged runs ([#58](https://github.com/VirusHacks/parkinson-disease/issues/58)).
- **First paired measurements.** On easy seeds 101 and 202, the same model with the adapter
  disabled scored higher than with it (0.755 and 0.832 against 0.740 and 0.735), and produced no
  unparseable actions where the adapter produced 7 and 6. Two seeds establish nothing on their
  own. The protocol and a script for the full comparison are in
  [EVALUATING_THE_ADAPTER.md](./EVALUATING_THE_ADAPTER.md).
- **Variable LLM inference.** Some saved LLM inference runs were unseeded, and repeated runs with
  the same seed differ because of sampling ([#59](https://github.com/VirusHacks/parkinson-disease/issues/59)).

## 4. Scope

- **No path to clinical use.** Nothing here supports using a policy, or the simulator, to program
  real devices or inform patient care. Moving toward clinical use would need validation on
  patient data, prospective safety analysis and regulatory review, none of which this project
  attempts.
- **What the benchmark is for.** It's intended for comparing control policies *within* this
  simulator and for studying LLM agents on a long-horizon, safety-constrained control task.
