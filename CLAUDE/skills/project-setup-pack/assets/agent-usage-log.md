# Agent usage log and KPIs

One row per agent run, written by the main session when the run finishes,
from the agent's own finish report. Compare later: the same agent fresh or
woken again, routes against each other, and tokens per model (a top-model
token costs more than a build-model token). No usage % column: other sessions
share the meter.

## Agent runs

| Date ({{TIMEZONE}}) | PR or thread | Agent | Model | Fresh or woken | Tokens | Tool uses | Minutes | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Merged PRs

| Date | PR | Route | Mode | Agent runs (plan / build / test / review) | Findings (Blocker / High / Medium / Low) | Escapes | Tokens |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Escapes

A bug found after a merge that a review or test should have caught.

| Date found | PR it came from | What | Agent that should have caught it | Fix PR |
| --- | --- | --- | --- | --- |

## KPI reviews

Every {{KPI_EVERY}}: tokens per PR by route, findings per review, escapes per
agent. Low numbers go to {{OWNER}} with a recommendation.

| Date | PRs covered | Finding | Recommendation | Decision |
| --- | --- | --- | --- | --- |
