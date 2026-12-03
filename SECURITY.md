# Security policy

## Supported versions

MotorAssistEnv is pre-1.0. Security fixes go to the latest commit on `main` and the most
recent release.

## Reporting a vulnerability

**Please don't report security problems in public issues.**

Report privately through GitHub:
**Security → Report a vulnerability** on this repository (private vulnerability reporting).
If that isn't available to you, email the maintainers at virustechhacks@gmail.com.

Please include:

- what's affected (file, endpoint, version or commit),
- how to reproduce it,
- the impact you expect.

We aim to acknowledge reports within 7 days and will keep you updated until there's a fix.
We're happy to credit reporters in the release notes unless you'd rather stay anonymous.

## Scope

In scope:

- the environment server (`parkinsons_Motor/server/`) and Python client,
- the training, evaluation and inference scripts,
- the 3D viewer served at `/viewer`,
- secrets or personal data accidentally committed to this repository.

Out of scope:

- vulnerabilities in third-party dependencies (please report those upstream; see
  [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md)),
- the public Hugging Face Space's hosting infrastructure.

## Not a medical device

MotorAssistEnv is a research simulator. It doesn't control, and mustn't be connected to,
real stimulation hardware or patients. Reports showing that its outputs could be mistaken
for clinical guidance are welcome as regular issues.
