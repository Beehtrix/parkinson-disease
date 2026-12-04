# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
aims to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Before 1.0, minor
versions may contain breaking changes. Any change that alters environment dynamics, rewards,
graders or reported results is called out explicitly.

## [Unreleased]

### Added
- `THIRD_PARTY_NOTICES.md`, listing bundled and runtime third-party material and their licences.
- GPL-3.0 licence text, provenance notes and citation for the Fleming et al. (2023) model data.
- CC-BY-4.0 attribution for the brain model in the 3D viewer.
- Code of conduct (Contributor Covenant 2.1), security policy, citation metadata (`CITATION.cff`).
- Issue forms (bug, feature, research question), pull request template and `CODEOWNERS`.
- Intended-use and medical disclaimer in the README.
- An index of every artefact in `outputs/`, with its producer and status.

### Changed
- The Fleming downsampling tool moved to `scripts/data/downsample_fleming_outputs.py`. It now
  writes to a separate output directory and can't overwrite its input.
- The README describes the project rather than the hackathon. Unsupported clinical claims were
  rephrased.

- **Results:** `outputs/benchmark/benchmark_eval.*` regenerated with the current environment. The
  previous report came from an earlier version of the tasks and graders and used legacy task ids.
  Every policy's score changed (e.g. `hard`/`no_dbs` 0.512 → 0.047; `easy`/`safety_aware` now 0/4
  successes instead of 4/4). Reports now record the commit they were generated from.

### Fixed
- Benchmark and plotting scripts in `scripts/` resolved the repository root to `scripts/`, so
  they read `.env` and wrote outputs in the wrong place.

### Removed
- Duplicate root copy of the training notebook. Use `notebooks/colab_train_parkinson_assist.ipynb`.
- Unused root shims `parkinsons_Motor/eval_suite.py` and `parkinsons_Motor/tremor_policy_search.py`.
  Use `python -m parkinsons_Motor.evaluation.eval_suite` / `.tremor_policy_search`.
- Dead legacy viewer sources and an inert nested workflow.
- `parkinsons_Motor.tasks.dbs_tasks`, an unused re-export module; import from `parkinsons_Motor.tasks`.

### Security
- Repository history was rewritten before the public release to remove a leaked API key, machine-specific tool settings, hackathon-only material and unused simulation
  outputs. Contributors with older clones should re-clone.

## [0.1.0] - 2026-04-30

Initial version developed for the OpenEnv Hackathon India 2026: environment, ten tasks,
graders, GRPO training pipeline, evaluation scripts and 3D viewer.

[Unreleased]: https://github.com/VirusHacks/parkinson-disease/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/VirusHacks/parkinson-disease/releases/tag/v0.1.0
