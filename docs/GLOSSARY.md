# Glossary

Terms used across the MotorAssistEnv docs, for readers coming from either machine learning or
neuroscience. Where a term has a specific meaning in this project, that meaning is given.

## Clinical and neuroscience terms

| Term | Meaning |
|---|---|
| **DBS** (deep brain stimulation) | Electrical stimulation delivered by electrodes implanted in the brain, here in the subthalamic nucleus, to reduce Parkinson's motor symptoms. |
| **aDBS** (adaptive / closed-loop DBS) | DBS whose settings are adjusted automatically from measured signals, rather than fixed by a clinician between visits. The agent in this environment plays that role. |
| **STN** (subthalamic nucleus) | A small deep-brain structure and the usual DBS target in Parkinson's disease. |
| **LFP** (local field potential) | The aggregate electrical activity recorded near the electrode; the source of biomarkers such as beta power. |
| **Beta band / beta ARV** | Oscillations at roughly 13–30 Hz associated with bradykinesia and rigidity. `beta_arv` is its average rectified value, normalised to [0, 1] in the observation. |
| **Tremor ARV** | Average rectified value of the tremor-band signal; `tremor_arv` in the observation. |
| **sEMG** | Surface electromyography: muscle activity measured on the skin; `semg_arv` in the observation. |
| **Amplitude** | Stimulation current (mA). The action's `dbs_amplitude`, clipped to the effective ceiling (see TASKS.md). |
| **Pulse width** | Duration of each stimulation pulse. In this project it's given in **milliseconds** (0.06–0.20 ms = 60–200 µs). |
| **Frequency** | Pulses per second (Hz), 60–185 Hz here; around 130 Hz is the common clinical setting. |
| **Entrainment** | The fraction of cortical axon collaterals driven by stimulation, looked up from the Fleming model's amplitude × pulse-width sweep (`dbs_entrainment`). |
| **Side-effect load** | Accumulated burden of stimulation side effects (`side_effect_load`). Each task sets a maximum, the safety budget. |
| **Therapeutic window** | The range of settings that relieves symptoms without unacceptable side effects. |
| **Dyskinesia** | Involuntary movements, often from excess dopaminergic medication or stimulation; simulated as `dyskinesia_spike` events. |
| **L-DOPA (levodopa)** | The main Parkinson's medication. Its blood level cycles over hours; `medication_phase` tracks the simulated cycle. |
| **Off-medication crisis** | A period when medication has worn off and symptoms worsen sharply; simulated as `off_med_crisis` events. |
| **Tachyphylaxis** | Diminishing response to the same stimulation over time; simulated as an event and through adaptation. |
| **Microlesion effect** | Temporary symptom reduction and swelling after electrode implantation, which makes stimulation feel stronger. `surgical_followup` caps amplitude at 0.6 mA during this window. |
| **Impedance** | Electrical resistance at the electrode; impedance surges reduce the current actually delivered. |

## Machine-learning and project terms

| Term | Meaning |
|---|---|
| **OpenEnv** | Meta's framework for RL environments served over HTTP/WebSocket (`reset`, `step`, `state`). MotorAssistEnv is an OpenEnv environment. |
| **Episode / step** | One simulated session (36–150 steps, depending on the task); one step is a 20 ms control decision. |
| **Seed** | The integer that fixes an episode's randomness. The same task and seed always give the same episode (tested). |
| **Task** | A scenario with its own patient profiles, events, caps and success threshold; ten public tasks are listed in `openenv.yaml`. |
| **Patient profile** | One of four fixed sets of scaling coefficients (balanced, responsive, fragile, refractory) applied to the calibrated trajectory. |
| **Reward** | The dense per-step signal returned by `step()`. |
| **Grader score** | The episode's final benchmark score in [0, 1], from nine weighted components minus hard-failure penalties. |
| **Success threshold** | The grader score an episode must reach to count as a success, per task. |
| **Oracle baseline** | A policy using information agents never see. The `reference` baseline reads the source model's own controller output. |
| **SFT** | Supervised fine-tuning: here, training the LLM on actions from a heuristic controller before RL. |
| **GRPO** | Group Relative Policy Optimization: an RL method that scores several completions for the same prompt and learns from their reward differences within the group. |
| **LoRA** | Low-rank adaptation: a small set of trainable weights added to a frozen model; the released model is a LoRA adapter for Qwen3-4B. |
| **KL divergence** | During training, how far the trained policy has moved from the base model. |
| **Golden scores** | Pinned results of a fixed policy (`tests/data/golden_scores.json`); a change means dynamics, rewards or graders changed. |
