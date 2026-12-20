# OpenTow

An attempt at Houston's first analytical dashboard on towing data.
Live at https://opentow.io (Cloudflare Pages, deploys from `main`,
output folder `site/`, no build step).
Stack: dbt + DuckDB, Python, static site in `site/`.

## Read first

- `docs/conceptual-model.md` — settled model and ubiquitous language.
  Read before modelling or naming anything. Pointer only; do not
  import it into context by default.
- `data/samples/govtow/README.md` — sample provenance and redaction.

## Project rules

- Modelling follows domain-driven design. The conceptual model is
  authoritative for language, scope, counting, and metrics — it is
  not restated here. Source terms are a foreign context, translated
  at the boundary, never adopted raw.
- No PII in this public repo. Samples are redacted; keep them that
  way. Never commit real VINs, plates, phone numbers, owner details.
- Meaningful work gets a timestamped build-log entry in
  `site/index.html`, newest first.
- Trunk-based development: one main branch, short-lived branches at
  most, merge to main often. Production deploys from GitHub releases,
  not from every push to main.

## Verify

- `pre-commit run --all-files` — ruff, ruff-format, sqlfluff, basic
  hooks. Style rules live in `pyproject.toml` and `.sqlfluff`; do not
  restate them here.
- dbt commands land here once the project is scaffolded
  (`dbt build --select <model>+` for one model, full `dbt build`
  before calling work done). Never loosen a failing dbt test to make
  it pass; ask before `--full-refresh` or grain changes.
- Site changes: check the live page after deploy, animation included.

## Working rules

Karpathy-inspired (multica-ai/andrej-karpathy-skills), caution over
speed, judgment for trivial tasks:

1. Think before coding — state assumptions, surface tradeoffs, ask
   when unclear instead of picking silently.
2. Simplicity first — minimum code that solves it, nothing speculative.
3. Surgical changes — touch only what you must, clean up only your
   own mess, match existing style.
4. Goal-driven execution — define success criteria, loop until verified.

Development is test-driven: write the failing test first (dbt tests
for models, pytest for Python), then make it pass. A bug fix starts
with a test that reproduces it.

## Lessons

- Conceptual model before technical details. Staging/table talk during
  modelling confused scope.
