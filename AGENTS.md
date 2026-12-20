# OpenTow

Houston's first towing dashboard.
Live at https://opentow.io (Cloudflare Pages, deploys from `main`,
output folder `site/`, no build step).
Stack: dbt + DuckDB, Python, static site in `site/`.

## Read first

- `docs/conceptual-model.md`: the model and ubiquitous language,
  settled. Read it before modelling or naming anything. Don't import
  it into context by default; this is a pointer, not an import.
- `data/samples/govtow/README.md`: where the samples came from and
  how they were redacted.
- `docs/metrics.md`: questions, measures, and breakdowns.
- `docs/source.md`: GovTow scope rules, counting rules, unknowns, and
  sample evidence.
- `docs/decisions.md`: the decision log, and what is deferred.

## Project rules

- Modelling follows domain-driven design. For language, scope,
  counting, and metrics, the conceptual model wins, and this file
  doesn't repeat it. Source terms come from a foreign context:
  translate them at the boundary, never adopt them raw.
- No PII in this public repo. Samples are redacted; keep them that
  way. Never commit real VINs, plates, phone numbers, owner details.
- Work worth noting gets a dated build-log entry in
  `site/index.html`, newest first.
- Prose goes through the humanizer skill before it ships: README,
  docs, site copy, build-log entries. Skill:
  https://github.com/blader/humanizer (`npx skills add
  blader/humanizer`). Run it as a separate pass, not from memory of
  its rules. Code, commands, paths, and data stay untouched.
- Trunk-based development: one main branch, short-lived branches at
  most, merge to main often.

## Verify

- `pre-commit run --all-files`: ruff, ruff-format, sqlfluff, basic
  hooks. Style rules live in `pyproject.toml` and `.sqlfluff`; do not
  restate them here.
- Add dbt commands here once the project is scaffolded
  (`dbt build --select <model>+` for one model, full `dbt build`
  before calling work done). Never loosen a failing dbt test to make
  it pass; ask before `--full-refresh` or grain changes.
- Site changes: check the live page after deploy, animation included.

## Working rules

From Karpathy's observations, via
multica-ai/andrej-karpathy-skills. Caution over speed; use judgment
for trivial tasks:

1. Think before coding: state assumptions, surface tradeoffs, ask
   when unclear instead of picking silently.
2. Simplicity first: minimum code that solves it, nothing speculative.
3. Surgical changes: touch only what you must, clean up only your
   own mess, match existing style.
4. Goal-driven execution: define success criteria, loop until verified.

Development is test-driven: write the failing test first (dbt tests
for models, pytest for Python), then make it pass. A bug fix starts
with a test that reproduces it.
