# Claude Tooling

- **Helper scripts under `~/.claude` must run on the WSL system `python3` (3.9)
  and on 3.10+.** Avoid 3.10-only syntax (`X | None` in runtime-evaluated
  positions, `zip(strict=...)`, `match`) or add `from __future__ import
  annotations`, and verify on both (`uv run --python 3.9 python ...` and
  `--python 3.12`) before calling a change done. This is for personal tooling;
  project code follows that project's own `pyproject.toml`. (Added 2026-10-14,
  logbook helper: it failed on `str | None` under the system 3.9.)
- **Mirror `~/.claude` changes into the `cr-misc-function` template.** When a
  skill, command or `CLAUDE.md` under `~/.claude` is changed, make the same
  change in the matching `CLAUDE/` file of `cr-misc-function` on the same
  branch, replacing company-specific values with the placeholders listed in
  `CLAUDE/README.md` (the repo is public). Leave it uncommitted unless asked.
  If the template has already drifted from the live file, fix that too in the
  same pass instead of only reporting it. Logbook data and real config values
  never go into the repo. (Added 2026-10-14, seen in two repos: the user asked
  to mirror a skill change and to update the template in the same branch.)
