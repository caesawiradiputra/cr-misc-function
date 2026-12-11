# Customize per project

Every value that differs per project is a placeholder in `{{DOUBLE_BRACES}}`.
The example values come from one product build. Do not copy them without
asking. This repo is public: never write a company name, a client name, a
person's name or a real address into a filled-in copy that stays here.

## Placeholders

### People and time

| Placeholder | What it is | Example | How to choose |
| --- | --- | --- | --- |
| `{{OWNER}}` | The person who decides scope and merges | the owner | The one person who says yes. Agents never merge. |
| `{{TIMEZONE}}` | The zone for every time in replies and logs | WIB (UTC+7) | The owner's zone. |
| `{{WORKING_DAYS}}` | Days the owner has a day job, if any | Mon to Fri | Used for the reserve in usage pacing. |

### Models

| Placeholder | What it is | Example | How to choose |
| --- | --- | --- | --- |
| `{{PLAN_MODEL}}` | Plans and reviews (the strongest judgement) | the top model | The best model the plan allows. |
| `{{BUILD_MODEL}}` | Builds from a reviewed plan, small fixes, docs | the mid model | Cheap and fast; follows patterns well. |
| `{{TEST_MODEL}}` | Tests the app, builds risky parts | the second-best model | Strong, but cheaper than `{{PLAN_MODEL}}`. |
| `{{LEAN_MODEL}}` | Runs the `{{PLAN_MODEL}}` agents in lean mode | `{{TEST_MODEL}}` | Used when `{{PLAN_MODEL}}` usage is short. |

Use model aliases in agent files. An older CLI that does not know an alias
needs the full model id.

### Usage pacing

| Placeholder | What it is | Example | How to choose |
| --- | --- | --- | --- |
| `{{WINDOW_HOURS}}` | Length of the short usage window | 5 | From the plan. |
| `{{SPARE_PER_HOUR}}` | Spare % kept for each hour left in the window | 20 | 100 / `{{WINDOW_HOURS}}` paces evenly. |
| `{{HEAVY_JOB}}` | Size of a "heavy job" | more than 10% of the window, or 4+ agent runs | Set from the run log after a week. |
| `{{WEEKLY_RESET}}` | When the weekly limit resets | Friday 00:00 | From the plan. |
| `{{DAY_RESERVE}}` | Weekly % kept free per working day left | 5 | 0 if the account is only for this project. |
| `{{TOP_MODEL_DAILY}}` | Even daily share of the top model's weekly limit | 14 (100 / 7) | 100 / days in the week. |

### Branches and CI

| Placeholder | What it is | Example | How to choose |
| --- | --- | --- | --- |
| `{{PROD_BRANCH}}` | Production | `main` | What the repo has. |
| `{{STAGING_BRANCH}}` | Staging, clean history | `dev` | What the repo has. |
| `{{TEST_BRANCH}}` | Shared testing, may be reset | `sit` | Leave out if the project has no test environment. |
| `{{WORK_PREFIXES}}` | Work branch prefixes | `fea/`, `fix/`, `chore/` | What the repo has. |
| `{{CHECK_COMMAND}}` | The full local check before a PR | `uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest -n auto` | The project's lint, format, type and test commands. |
| `{{CI_TARGET_MINUTES}}` | Target length of one CI run | 10 | Keep it short; CI minutes cost money. |

### Code

| Placeholder | What it is | Example | How to choose |
| --- | --- | --- | --- |
| `{{LANGUAGE_VERSION}}` | Language and version | Python 3.11 | From the manifest. |
| `{{ENV_PREFIX}}` | Env var prefix | `MYAPP` | The product name, upper case, no `_`. |
| `{{DOMAINS}}` | The allowed first segment of a key | `core`, `auth`, `customers`, `sales`, `settings` | The project's modules. Add one in the PR that first uses it. |
| `{{FILE_SIZE_SOFT}}` / `{{FILE_SIZE_MAX}}` | Lines per file: aim and ceiling | 500 / 800 | Smaller files cost fewer tokens to read. |
| `{{RISK_PATHS}}` | Paths where a mistake costs data, access or money | migrations, sign-in, permissions, money, secrets, deploy and CI, dependencies | List exact paths, checked against the tree. |
| `{{UI_LANGUAGES}}` | Languages of the user interface | EN, ID | Every string goes in each one. |

### Files

| Placeholder | What it is | Example |
| --- | --- | --- |
| `{{PLANS_DIR}}` | Ticket files, one per PR | `docs/plans/` |
| `{{REVIEWS_DIR}}` | Review files, one per reviewer and PR | `docs/reviews/` |
| `{{RULES_DIR}}` | The rules files from this pack | `docs/rules/` |
| `{{KNOWLEDGE_DIR}}` | The knowledge bundle (optional) | `docs/knowledge/` |
| `{{DECISIONS_FILE}}` | Decisions with their reason | `docs/decisions.md` |
| `{{USAGE_LOG}}` | Agent run log and KPIs | a file outside the repo that every session can reach |
| `{{KPI_EVERY}}` | When to review the run log | every 10 merged PRs or monthly |

## Setup questions

Ask these in one message, each with your recommended answer:

1. Who decides and merges? Which time zone?
2. Which models does the plan have? Is the top model short (use lean mode from
   the start)?
3. Does the account also serve a day job? How much weekly usage stays free for
   it?
4. Which branches exist? Is there a test environment (a `{{TEST_BRANCH}}`)?
5. What is the stack, and what is the full local check command?
6. Which paths are risk paths (data, access, money, deploy)?
7. Which UI languages, if any?
8. Which parts of the pack to leave out? (A solo script repo may need only
   commits, branches and writing style.)
9. Writing style for replies: Simplified Technical English, or the owner's own?

## Size of the setup

| Project | Take |
| --- | --- |
| Script or small library | Writing style, commits, branch flow, changelog, code conventions |
| App with one builder | Add: ticket file, review routine, proof of done, decisions |
| App with build agents | The whole pack |
