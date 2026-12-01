# Data Lake / DataWorks Conventions

Scoped to data-lake pipelines and DataWorks nodes; not rules for other work.
(Added 2026-10-14, a data-pipeline repo PROJ-1869 session.)

- **The `dt` partition key is plain `yyyymmdd`.** Don't append a suffix such as
  `_full` or change the format. A one-off load (initial seed) gets a plain `dt`
  that no scheduled run ever writes, so `writeMode: truncate` cannot replace it.
  (The user rejected `_full` twice: "that broke the convention of dt =
  yyyymmdd only".)
- **DataWorks nodes receive `${bizdate}` only.** Derive any other date through
  the node's scheduling parameter (for example `bizdate=$[yyyymmdd-182]` on the
  odps node for a six-month cutoff) instead of inventing `${cutoff_date}`-style
  parameters. Check the node's parameter against the run log before relying on it.
- **Test a data fix along the lineage, layer by layer.** Check the upstream
  inputs the fix depends on (columns exist, are populated, fresh, the right
  row counts; a silver model can union several raw sources, so count each),
  the changed model itself (the distribution the fix should change), and the
  downstream models that read it (they still build, row counts and null rates
  look sane, no fan-out; `dbt ls --select <model>+` lists dependents). Gather
  evidence at each hop before trusting the next, because `COALESCE` and
  `LEFT JOIN` fallbacks downstream can hide a wrong or empty upstream layer.
  Keep runs scoped to the models involved. (Added 2026-10-14, seen in two
  lakehouse sessions.)
