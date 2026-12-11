# Build agents

Agents are split by the kind of judgement they need, not by task. Each kind
gets the model that fits it. Files are the shared context: subagents cannot
talk to each other.

## Model split

- `{{PLAN_MODEL}}` plans and reviews. Why: a wrong plan or a missed finding
  costs most; this is where the best judgement pays.
- `{{BUILD_MODEL}}` builds from a reviewed plan, does small fixes and writes
  docs. Why: pattern work does not need the top model.
- `{{TEST_MODEL}}` tests the app off-script and builds the risky parts. Why:
  risky code and real-use testing need a strong model; it is cheaper than
  `{{PLAN_MODEL}}`.
- `{{OWNER}}` merges. Why: the owner decides what ships.

## Roles

One file per agent in `.claude/agents/` (templates in `assets/agents/`).
A small project can start with four: `tech-planner`, `builder`,
`code-reviewer`, `app-tester`.

| Agent | Model | Does | Never |
| --- | --- | --- | --- |
| `product-planner` | `{{PLAN_MODEL}}` | Should we build it; what each user role sees; scope | Write code or the technical plan |
| `tech-planner` | `{{PLAN_MODEL}}` | The plan (ticket file); marks each part `builder` or `core-builder`; picks reviewers | Write app code |
| `builder` | `{{BUILD_MODEL}}` | Builds from the plan; fixes findings | Invent a core piece, migration or permission rule |
| `core-builder` | `{{TEST_MODEL}}` | Builds parts on a risk path that the plan marks | Build parts not marked for it |
| `fixer` | `{{BUILD_MODEL}}` | A whole small fix alone | Touch a risk path; review itself |
| `writer` | `{{BUILD_MODEL}}` | Docs and UI strings in step with the change | Change code |
| `app-tester` | `{{TEST_MODEL}}` | Uses the app like a real person, off-script, phone and desktop | Fix code; fake a result |
| `code-reviewer` | `{{PLAN_MODEL}}` | Reviews the plan, then the finished diff | Assume the author is right |
| `security-reviewer` | `{{PLAN_MODEL}}` | Reviews changes on `{{RISK_PATHS}}` | Run when no risk path is touched |
| `docs-reviewer` | `{{PLAN_MODEL}}` | Checks docs are true, plain and the same in each language | Run on code-only PRs |

Testers report and never fix. Why: the checker is not the fixer.
The `code-reviewer` fixes only what the builder got wrong twice, or a small High
in the batched fix pass. The `security-reviewer` fixes only hard findings in its
area; the `code-reviewer` checks those fixes.

## Routes

The main session picks the route before any agent runs and names it on the
checklist (`Route: small fix`). The owner can override. Why: no agent is added
"to be safe".

| Route | Agents |
| --- | --- |
| Feature or batch with screens | `product-planner`, `tech-planner`, plan review, `builder`, `app-tester`, `writer`, PR review |
| Plus a migration, permission or money | add `core-builder`, `security-reviewer` |
| Small fix (no risk path, no new screen, about 5 files or fewer) | `fixer`, `code-reviewer` |
| Larger fix, no risk path | `builder`, `app-tester` if a screen changed, `code-reviewer` |
| Fix on a risk path; CI, deploy or dependency change | `builder` or `core-builder`, `code-reviewer`, `security-reviewer` |
| Refactor, move only | `tech-planner`, `builder`, `code-reviewer` |
| Docs or wording only | `writer`, `docs-reviewer` |
| Pricing, offer or pitch question | `product-planner` alone, no ticket |

- At most three `{{PLAN_MODEL}}` runs on a small PR; more needs the owner's
  yes. Why: cost stays in step with risk.
- The `fixer` stops and hands back when the fix touches a risk path or grows
  past about five files.
- When the repo's agents are not loaded (the session started outside the
  repo), run them as general-purpose agents with the agent file's model and
  text. Why: same roles, same models.

## Lean mode

When `{{PLAN_MODEL}}` usage is short, the owner switches to lean mode, named on
the checklist as `Mode: lean`.

- The `{{PLAN_MODEL}}` agents run on `{{LEAN_MODEL}}`. The main session passes
  the model in the launch call. The `model:` lines in the agent files do not
  change. Why: one place for the normal model; lean mode is a launch choice.
- Each agent file has one line that says which model it uses in lean mode.
- Drop `docs-reviewer` first. Never drop `security-reviewer`. Why: security
  protects client data; docs can be checked later.
- In lean mode the main session checks the docs itself, as a dated section in
  the ticket that follows the `docs-reviewer` checklist.

## Ticket file

- One ticket file per PR: `{{PLANS_DIR}}YYYY-MM-DD-<topic>.md`, from
  `assets/ticket-template.md`, committed with the PR.
- The first agent of the route creates it. Every later agent reads it in full
  first, then appends its own dated section. Never rewrite the file or another
  agent's section. Why: subagents cannot talk to each other; the file is the
  shared memory.
- A builder or tester who is unsure writes a question in the ticket and goes on
  with the parts it does not block. The planner answers; that answer stands.
  Still disputed after one exchange, or it changes scope, money or data: the
  owner decides. Why: no open-ended agent debate.
- A fix loop still open after two rounds stops and goes to the owner with a
  recommendation. Why: no endless rounds.
- Merged tickets are history, not a source to search. Lasting facts go into
  the knowledge docs. Why: old tickets cost nothing until needed.
- Size: a small fix about 1 to 3 KB, a batch about 10 to 30 KB. Past about
  40 KB the planner sums up the settled sections.

## Naming who did it

- Every checklist step and result reply names the agent and model
  (`Build: builder ({{BUILD_MODEL}})`; no agent: `main session (<model>)`).
- Every PR body has a **Who did what** line, with `skipped` for a step that did
  not run, and the model that really ran. Example:
  `Plan: tech-planner (<model>) · Build: builder (<model>) · Test: app-tester (<model>) · Review: code-reviewer (<model>) · Security: skipped`.
  Why: a lasting record of which model did what.

## Run log and KPIs

- After each agent run, each merged PR and each bug found after a merge (an
  "escape"), the main session adds a row to `{{USAGE_LOG}}`
  (`assets/agent-usage-log.md`). The agent never writes it. Why: change an
  agent on numbers, not feel.
- Columns: tokens, tool uses, minutes, fresh or woken again. No usage %:
  other sessions share the meter.
- Review the KPIs `{{KPI_EVERY}}`: cost per PR, findings per review, escapes
  and which agent should have caught each. Bring low numbers to the owner with a
  recommendation (sharpen a checklist, change a model, add or drop an agent).
