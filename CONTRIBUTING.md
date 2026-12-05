# Contributing to MotorAssistEnv

Thanks for your interest! Contributions of all sizes are welcome: bug reports, fixes, tests,
docs, new tasks and patient profiles, baselines, and critiques of the modelling itself.

By taking part you agree to follow the [Code of Conduct](./CODE_OF_CONDUCT.md).

## Ways to contribute

- **Report a bug** or **propose a feature** with the issue forms.
- **Question the science.** If a modelling assumption, reward term or reported number looks
  wrong, open a *Research question or validity concern*. These are among the most valuable
  contributions to a research benchmark.
- **Pick up an issue** labelled `good first issue` or `help wanted`, or one of the priorities in
  [ROADMAP.md](./ROADMAP.md). Comment first so nobody
  duplicates work.
- **Security problems** go through [SECURITY.md](./SECURITY.md), never public issues.

## Development setup

Requirements: Python ≥ 3.10, [uv](https://docs.astral.sh/uv/), and
[Git LFS](https://git-lfs.com). The calibration data is stored in LFS. Without it you get
pointer files, and the environment fails to load.

```bash
git lfs install
git clone https://github.com/<your-username>/parkinson-disease.git   # your fork
cd parkinson-disease
git lfs pull

cd parkinsons_Motor
uv sync --extra dev        # creates parkinsons_Motor/.venv
# add --extra analysis for the plotting scripts and training dashboards
cd ..
```

Check that everything works:

```bash
cd parkinsons_Motor && uv run pytest     # runs every public task end to end
```

Common tasks are also available through `make` (run `make help`: `make install`, `make test`,
`make lint`, `make serve`, …).

Install the git hooks (ruff, YAML/TOML checks, large-file and secret scanning) so problems are
caught before you commit:

```bash
uvx pre-commit install
```

Run the environment server (OpenEnv HTTP/WebSocket API on port 8000):

```bash
cd parkinsons_Motor && uv run server
curl localhost:8000/health    # {"status":"healthy"}
```

Tests marked `network` talk to the live Hugging Face Space. They're skipped unless you pass
`--run-network`.

## Making a change

1. **Open or find an issue** describing the problem, unless it's a typo-sized fix.
2. **Branch from `main`** in your fork. Name it `<type>/<short-description>`, e.g.
   `fix/grader-nan-on-empty-episode`.
3. **Keep the change focused.** One logical change per pull request makes review fast and
   history readable.
4. **Write commits in [Conventional Commits](https://www.conventionalcommits.org/) style:**
   `fix:`, `feat:`, `docs:`, `test:`, `refactor:`, `chore:`, `ci:`. Add an optional scope,
   e.g. `fix(graders): …`. In the body, explain *why*.
5. **Open a pull request** against `main`, fill in the template and link the issue
   (`Fixes #123`). Code owners are requested for review automatically.
6. Pull requests are **squash-merged** once checks pass and a maintainer approves (see
   [MAINTAINERS.md](./MAINTAINERS.md) for who maintains what and how changes are accepted).

## Changes that affect results

MotorAssistEnv backs published benchmark and training numbers. If your change alters
environment dynamics, calibration, events, rewards, graders or task definitions:

- say so in the pull request and give before/after numbers for the affected tasks and seeds,
- update or regenerate the affected files in `outputs/` and any doc that quotes them
  (see [`outputs/README.md`](./outputs/README.md)),
- regenerate the golden scores with `python -m parkinsons_Motor.tests.golden` (the
  `test_golden_scores` test fails until you do) and explain the change,
- add a line to the `Unreleased` section of [CHANGELOG.md](./CHANGELOG.md).

The environment is deterministic for a given task and seed, so before/after comparisons are
exact.

## Research contributions

New tasks, patient profiles, clinical events or reward terms should cite their source:
a paper, clinical guideline or dataset, in the pull request and in the relevant doc.
Parameter ranges should stay within clinically reported values. Remember that this is a
research simulator, not a medical device (see the README's intended-use section).

## Third-party material and licensing

Contributions are accepted under the project's [MIT License](./LICENSE). If you add code,
data or assets from elsewhere, check that the licence allows it and add it to
[THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md). Never commit secrets: API keys belong
in a local `.env`, which is gitignored.

## Use of AI assistants

AI coding assistants are fine to use. You're responsible for every line you submit:
understand it, test it, and make sure it doesn't reproduce licensed code. If an assistant
did a substantial part of a change, mention it in the pull request description.

## Questions

Use GitHub Discussions or open an issue. We're happy to help you get started.
