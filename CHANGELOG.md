# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
aims to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Before 1.0, minor
versions may contain breaking changes. Any change that alters environment dynamics, rewards,
graders or reported results is called out explicitly.

## [Unreleased]

Open-source readiness work, ahead of making the repository public.

### Results and reproducibility

These entries change or qualify published numbers.

- `outputs/benchmark/benchmark_eval.*` regenerated with the current environment. The previous
  report came from an earlier version of the tasks and graders and used legacy task ids. Every
  policy's score changed (e.g. `hard`/`no_dbs` 0.512 → 0.047; `easy`/`safety_aware` now 0/4
  successes instead of 4/4). Reports record the commit they were generated from and give 95%
  confidence intervals.
- Published LLM results that no committed run backs are marked † in the README, RESULTS, BLOG and
  the model card. These are the trained model's projected scores, Qwen2.5-72B on medium/hard and
  all Mistral-7B scores (#60).
- `docs/TASKS.md`: the constant-policy table names its seeds and is recomputed by a test. Its
  `hard` row and the LLM column were corrected to the current environment and committed runs.
- WandB training logs and trainer configurations for both GRPO runs are committed in
  `outputs/training/`.
- Golden scores pin a fixed policy's results on every task. Tests now cover determinism,
  calibration against the raw Fleming data, grader invariants, and leakage of privileged data.

### Added
- `THIRD_PARTY_NOTICES.md`, plus a GPL-3.0 licence and provenance for the Fleming model data.
- CC-BY-4.0 attribution for the brain model in the viewer.
- Code of conduct, security policy, `CITATION.cff`, issue forms, pull request template,
  `CODEOWNERS`, `MAINTAINERS.md` and `ROADMAP.md`.
- Docs: limitations and threats to validity, a glossary, `references.bib` (DOI-verified), indexes
  of `outputs/` and `plots/`, a docs index, README sections on installation and citation, and an
  intended-use and medical disclaimer.
- CI:
  - lint (ruff), tests on Python 3.10–3.13 with coverage
  - a Docker build and health check of the Space image
  - CodeQL scanning
  - Dependabot, and pre-commit hooks with secret scanning
- `ruff.toml`, `.editorconfig` and a `Makefile` (`make help`).
- Package metadata, an `analysis` extra (matplotlib, pandas) and `parkinsons_Motor.__version__`.
- `/metadata` reports the environment's real name, description and version.
- A clear error when the calibration data is a Git LFS pointer file.

### Changed
- Documentation moved into `docs/`. The hackathon brief and self-assessment were removed. The
  README, Space card, notebook, model card and architecture docs were corrected.
- The Fleming downsampling tool moved to `scripts/data/` and no longer overwrites its input.
- Scripts read success thresholds from the task registry. `local_benchmark.py` used different
  values.
- `plot_model_benchmark.py` no longer falls back to synthetic data silently. Mock figures are
  labelled and kept separate.
- The calibrator reports through `logging` instead of printing.
- The viewer demo resolves legacy task ids in one place, and the viewer identifies itself as
  MotorAssistEnv.
- Code formatted with ruff. Import sorting, modern type annotations and more lint rule families
  are applied.

### Fixed
- GRPO training crashed with `NameError` when an episode failed before its first step.
- `inference.py` reported a genuine 0.0 grader score as the episode's mean reward.
- `inference.py` blocked the event loop with `time.sleep` inside coroutines.
- Scripts resolved the repository root to `scripts/`.
- The README quick-start example failed validation: the pulse width was given in µs.
- The client docstring used a non-existent `from_url`.
- Broken links in the notebook and the model card.

### Removed
- Duplicate root copy of the training notebook. Use `notebooks/colab_train_parkinson_assist.ipynb`.
- Unused modules: `parkinsons_Motor/eval_suite.py` and `parkinsons_Motor/tremor_policy_search.py`
  (use `python -m parkinsons_Motor.evaluation.…`), and `parkinsons_Motor.tasks.dbs_tasks` (import
  from `parkinsons_Motor.tasks`).
- Dead legacy viewer sources and an inert nested workflow.

### Security
- Repository history was rewritten before the public release to remove a leaked API key (since
  revoked), machine-specific tool settings, hackathon-only material and unused simulation
  outputs. Contributors with older clones should re-clone.
- Workflows use least-privilege tokens and SHA-pinned actions.

## [0.1.0] - 2026-04-30

Initial version developed for the OpenEnv Hackathon India 2026: environment, ten tasks,
graders, GRPO training pipeline, evaluation scripts and 3D viewer.

[Unreleased]: https://github.com/VirusHacks/parkinson-disease/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/VirusHacks/parkinson-disease/releases/tag/v0.1.0
