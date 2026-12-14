# Code conventions

The language's own style wins inside code. These rules cover what a style
guide does not.

## Names

- **Keys** use `domain__group__item`. A key is a string that is stored,
  configured or shared between modules: permissions, history event types,
  settings, feature switches, notification types. Two or three segments joined
  by exactly two underscores; each segment lowercase snake_case.
  - Permission = verb: `sales__quote__create`.
  - History event = past tense: `sales__quote__created`.
  - Setting = noun: `follow_ups__reminder__days_before`. In TOML or JSON the same
    path is nested; the flat form is used where the key must be one string.
  - Add-on switch inside a module: `sales__quote_builder`. A module id stays one
    segment: it is a domain.
  - The first segment comes from `{{DOMAINS}}`. A new domain is added in the PR
    that first uses it. A test checks every key.
  - Keys a client defines use the domain `custom`: `custom__customer__erp_number`.
  - Why: one look tells where a key belongs; grep finds every use.
- **Env vars**: `{{ENV_PREFIX}}_<GROUP>__<NAME>`, upper case
  (`{{ENV_PREFIX}}_DB__URL`). Why: the double underscore maps to nested config.
- **Multi-tenant data** (if the product has clients): a short fixed code per
  client marks names wherever data leaves the database (exports, stored files,
  logs: `tenant=abc`, never the client's name). Inside the database, one table
  per kind of record with a tenant id and row-level security.
- **Readable codes**: every record has a hidden UUID and a short readable code
  (`CUS-0042`), unique per client. Why: people talk in codes, systems in ids.
- **Where the language's own style wins (no `__`)**: code names, translation
  keys, API paths (kebab-case), JSON fields, table and column names, docs files,
  git branches, cloud resource names.
- **Files we make**: screenshots `domain__screen__width[__lang].png`.

## Code

- `{{LANGUAGE_VERSION}}`. Use the modern type syntax of that version (in Python
  3.10+: `X | Y`, `list[str]`, no `Optional` or `Union`). Strict type checking.
- Docstrings in one convention (Google style for Python). Lint and format with
  one tool and fixed rules. Tests are exempt from docstring rules.
- Business rules live in plain, testable functions (a `service` or `rules`
  module), not in route handlers. Routes stay thin: read input, check permission,
  call the rule, return. Why: rules can be tested without a server.
- Every route checks a permission, never a role name. Why: roles change per
  client; permissions do not.
- A new endpoint comes with its test and the screen that uses it. Why: each
  change is a working vertical slice.
- Module walls: use another module only through its public entry file; an
  import checker enforces it.
- File size: aim under `{{FILE_SIZE_SOFT}}` lines, ceiling `{{FILE_SIZE_MAX}}`.
  A CI step checks it; an allow-list entry needs the owner's yes.
- Add an import in the same edit as its first use. Why: lint-on-save can drop it
  in between.
- Follow how the repo already does it. Check that an example is right before
  copying it.

## Configuration before code forks

- Anything a client may want different (thresholds, labels, branding, modules
  on or off, step order, who may do what) is configuration, not a fork.
- Customizable by default: a change that touches client behaviour or roles gets
  a setting (on or off, a threshold, a role, an order, a hard stop) with a
  sensible default. No single hard-coded behaviour. Check this in every plan
  review. Why: the next client will want it different.
- New features sit behind a switch, so turning one off needs no deploy.

## Data and secrets

- No real client data, credentials or secrets in the repo, docs or logs. Seed
  data is generated; use `.example` domains.
- Logs and error reports carry ids, never names, emails or phone numbers.
- Migrations are expand and contract: each works with the previous app version.
  No drop, rename or type change without a release that announced it.

## Comments and Markdown

- In `#`-comment files (`.env`, YAML, TOML, shell), an explanation above a
  disabled line uses `##`; the disabled line keeps one `#`. Why: removing one
  `#` switches the line on.
- Markdown: every code fence names a language (`text` for plain output), table
  separators are `| --- |`, no bare URLs, file and command names in backticks.
